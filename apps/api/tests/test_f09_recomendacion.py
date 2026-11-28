# ruff: noqa: E501
"""F09: recomendación explicada, guardia numérica, cadena de proveedores y decisión humana."""
import json
from decimal import Decimal

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from cba.ia.application import recomendacion as svc
from cba.ia.domain.guardia import numeros_inventados, numeros_permitidos
from cba.ia.domain.llm import LlmError, Solicitud, parsear_explicacion
from cba.ia.http.recomendaciones import get_cadena
from cba.ia.infra.llm import (
    FakeLlm,
    OllamaLlm,
    PlantillaLlm,
    WorkersAiLlm,
    construir_cadena,
)
from cba.main import app
from cba.shared.config import Settings

D = Decimal
PAYLOAD = {
    "tipo": "compra",
    "insumo": {"id": "INS-01", "nombre": "Carne", "unidad": "g"},
    "stock": "440.0", "minimo": "1500.0",
    "regla": {"cantidad": "2560.0", "costo": "143.36", "explicacion_corta": "2x"},
    "ia": {"cantidad": "10866.2", "costo": "608.51", "horizonte_dias": 3, "pronostico": []},
    "precios": [],
}


def _json(**kw):
    base = {
        "resumen": "Carne: stock 440.0 g, mínimo 1500.0 g.",
        "opciones": [
            {"titulo": "IA", "accion": "Comprar 10866.2 g", "justificacion": "3 días", "riesgo": "bajo"},
            {"titulo": "Regla", "accion": "Comprar 2 560,0 g", "justificacion": "min-max", "riesgo": "corta"},
        ],
        "recomendada": "IA",
        "advertencias": [],
    }
    base.update(kw)
    return json.dumps(base)


def _fiel(sol):
    """LLM de mentira fiel: cita solo cifras del payload que recibe."""
    p = sol.payload
    return _json(
        resumen=f"Stock {p['stock']} g, mínimo {p['minimo']} g.",
        opciones=[
            {"titulo": "IA", "accion": f"Comprar {p['ia']['cantidad']} g",
             "justificacion": "Cubre la demanda", "riesgo": "bajo"},
            {"titulo": "Regla", "accion": f"Comprar {p['regla']['cantidad']} g",
             "justificacion": "min-max", "riesgo": "corta"},
        ],
    )


@pytest.fixture
def cadena_fake():
    return [FakeLlm(_fiel), PlantillaLlm()]


@pytest.fixture
def rec_db(db_sembrada):
    db_sembrada.execute(text("TRUNCATE recomendacion_auditoria, recomendacion RESTART IDENTITY CASCADE"))
    db_sembrada.commit()
    return db_sembrada


@pytest.fixture
def cliente(rec_db):
    yield TestClient(app)
    app.dependency_overrides.clear()


def _usar(cadena):
    app.dependency_overrides[get_cadena] = lambda: cadena


# --- guardia numérica ----------------------------------------------------------------------


def test_guardia_acepta_numeros_del_payload_en_ambos_formatos():
    ok = ["Comprar 10 866,2 g", "Comprar 10,866.2 g", "stock 440 g", "costo 608,51 Bs", "1.500,00"]
    assert numeros_inventados(ok, PAYLOAD) == []


def test_guardia_rechaza_numero_inventado():
    assert numeros_inventados(["Comprar 9999 g"], PAYLOAD) == ["9999"]
    # dentro de la tolerancia 0,01 pasa; fuera no
    assert numeros_inventados(["costo 608,52"], PAYLOAD) == []
    assert numeros_inventados(["costo 608,60"], PAYLOAD) == ["608,60"]


def test_numeros_permitidos_incluye_fechas_y_ids():
    p = {"x": {"f": "2026-11-29", "id": "INS-01"}}
    assert {D(2026), D(11), D(29), D(1)} <= numeros_permitidos(p)


# --- JSON / esquema ------------------------------------------------------------------------


def test_parsear_tolera_fences_y_rechaza_recomendada_inexistente():
    assert parsear_explicacion("```json\n" + _json() + "\n```").recomendada == "IA"
    with pytest.raises(LlmError):
        parsear_explicacion(_json(recomendada="otra"))
    with pytest.raises(LlmError):
        parsear_explicacion("no es json")
    with pytest.raises(LlmError):
        parsear_explicacion("")


# --- adaptadores ---------------------------------------------------------------------------


def _sol():
    return Solicitud([{"role": "user", "content": "hola"}], PAYLOAD, "es")


def test_workers_ai_arma_la_peticion_correcta():
    vistas = []

    def handler(req: httpx.Request) -> httpx.Response:
        vistas.append(req)
        return httpx.Response(200, json={"result": {"choices": [{"message": {"content": "{}"}}]}})

    llm = WorkersAiLlm("ACC1", "tok-secreto", transport=httpx.MockTransport(handler))
    assert llm.generar(_sol()) == "{}"
    req = vistas[0]
    assert str(req.url) == (
        "https://api.cloudflare.com/client/v4/accounts/ACC1/ai/run/@cf/zai-org/glm-4.7-flash"
    )
    assert req.headers["authorization"] == "Bearer tok-secreto"
    cuerpo = json.loads(req.content)
    assert cuerpo["chat_template_kwargs"] == {"enable_thinking": False}
    assert cuerpo["messages"] == [{"role": "user", "content": "hola"}]
    assert cuerpo["max_tokens"] > 0


def test_workers_ai_content_null_o_http_error_es_llmerror():
    nulo = httpx.MockTransport(
        lambda r: httpx.Response(200, json={"result": {"choices": [{"message": {"content": None}}]}})
    )
    with pytest.raises(LlmError):
        WorkersAiLlm("A", "t", transport=nulo).generar(_sol())
    caido = httpx.MockTransport(lambda r: httpx.Response(500))
    with pytest.raises(LlmError):
        WorkersAiLlm("A", "t", transport=caido).generar(_sol())
    with pytest.raises(LlmError):  # sin credenciales no sale a la red
        WorkersAiLlm("", "").generar(_sol())


def test_ollama_arma_la_peticion_correcta():
    vistas = []

    def handler(req):
        vistas.append(req)
        return httpx.Response(200, json={"message": {"content": "{}"}})

    OllamaLlm(modelo="qwen3.5:4b", transport=httpx.MockTransport(handler)).generar(_sol())
    assert str(vistas[0].url) == "http://localhost:11434/api/chat"
    cuerpo = json.loads(vistas[0].content)
    assert cuerpo["model"] == "qwen3.5:4b"
    assert cuerpo["think"] is False and cuerpo["stream"] is False


def test_plantilla_es_y_en_usa_solo_numeros_del_payload():
    for idioma in ("es", "en"):
        crudo = PlantillaLlm().generar(Solicitud([], PAYLOAD, idioma))
        expl = parsear_explicacion(crudo)
        assert numeros_inventados(expl.textos()[:-2], PAYLOAD) == []
    en = parsear_explicacion(PlantillaLlm().generar(Solicitud([], PAYLOAD, "en")))
    assert "Traditional rule" in en.recomendada or "AI" in en.recomendada


def test_cadena_segun_proveedor():
    nombres = lambda p: [c.nombre for c in construir_cadena(Settings(llm_provider=p))]  # noqa: E731
    assert nombres("workers_ai") == ["workers_ai", "ollama", "plantilla"]
    assert nombres("ollama") == ["ollama", "plantilla"]
    assert nombres("plantilla") == ["plantilla"]


# --- explicar: cadena y guardia ------------------------------------------------------------


def test_explicar_camino_feliz_con_fake():
    llm = FakeLlm(_json())
    expl, fuente, avisos = svc.explicar([llm, PlantillaLlm()], "compra", "manual", PAYLOAD, "es")
    assert fuente == "llm" and avisos == []
    assert expl.recomendada == "IA"
    # el LLM recibe el payload numérico y las reglas del prompt
    msgs = llm.llamadas[0].messages
    assert "10866.2" in msgs[1]["content"] and "DO NOT calculate" in msgs[0]["content"]


def test_explicar_guardia_descarta_numero_inventado():
    inventado = _json(resumen="Comprar 7777 g es lo mejor.")
    expl, fuente, avisos = svc.explicar([FakeLlm(inventado)], "compra", "manual", PAYLOAD, "es")
    assert fuente == "plantilla"
    assert avisos and "descartó" in avisos[0]
    assert "7777" not in expl.a_texto("es")


def test_explicar_fallback_workers_ollama_plantilla():
    mal = FakeLlm(LlmError("caído"))
    ollama = FakeLlm(_json())
    ollama.fuente = "local"
    _, fuente, _ = svc.explicar([mal, ollama, PlantillaLlm()], "compra", "manual", PAYLOAD, "es")
    assert fuente == "local"
    _, fuente, avisos = svc.explicar([mal, FakeLlm("basura"), PlantillaLlm()], "compra", "m", PAYLOAD, "en")
    assert fuente == "plantilla" and avisos == []


# --- HTTP: crear, listar, decidir ----------------------------------------------------------


def _alza(cliente):
    r = cliente.post("/precios", json={"insumo_id": "INS-01", "proveedor_id": "PROV-01",
                                       "precio": "56.00", "unidad_precio": "Bs/kg"})
    assert r.status_code == 201


def test_escenario_propuesta_para_ins01_tras_el_alza(cliente, cadena_fake):
    _usar(cadena_fake)
    _alza(cliente)
    r = cliente.post("/ia/recomendar", json={"motivo": "cambio_precio"})
    assert r.status_code == 201
    compra = r.json()
    assert compra["insumo_id"] == "INS-01" and compra["tipo"] == "compra"
    assert compra["motivo"] == "cambio_precio" and compra["nombre"]
    # compra = el mismo objeto que devuelve GET /ia/compra-sugerida
    directo = cliente.get("/ia/compra-sugerida", params={"insumo": "INS-01"}).json()
    assert set(compra["compra"]) == set(directo)
    assert compra["compra"]["ia"]["cantidad"] == compra["ia"]["cantidad"]
    assert compra["resultado"] is None
    # INS-11 también quedó propuesta
    todas = cliente.get("/recomendaciones", params={"estado": "propuesta"}).json()
    assert {x["insumo_id"] for x in todas} == {"INS-01", "INS-11"}
    assert compra["estado"] == "propuesta"
    assert compra["origen_datos"] == "sintetico"
    assert compra["regla"]["cantidad"] and compra["ia"]["cantidad"]
    assert D(compra["ia"]["cantidad"]) != D(compra["regla"]["cantidad"])
    assert compra["explicacion"] and compra["explicacion_fuente"] == "llm"
    assert compra["auditoria"][0]["accion"] == "crear"
    assert {p["producto_id"] for p in compra["precios"]} >= {"PROD-01"}
    assert {p["etiqueta"] for p in compra["precios"]} <= {"actual", "intermedio", "recupera_margen"}
    # visible para el admin: aparece en el listado filtrado y también bajo /api
    lst = cliente.get("/api/recomendaciones", params={"estado": "propuesta"}).json()
    assert any(x["insumo"]["id"] == "INS-01" for x in lst)
    assert cliente.get(f"/recomendaciones/{compra['id']}").json()["id"] == compra["id"]


def test_sin_llm_usa_plantilla_y_en_ingles(cliente):
    _usar([PlantillaLlm()])
    r = cliente.post("/ia/recomendar", json={"motivo": "manual", "insumo_id": "INS-11",
                                             "idioma": "en"})
    rec = r.json()
    assert rec["explicacion_fuente"] == "plantilla" and rec["idioma"] == "en"
    assert "Traditional rule" in rec["explicacion"]


def test_llm_con_numero_inventado_queda_plantilla_con_aviso(cliente):
    _usar([FakeLlm(_json(resumen="Comprar 123456 g ya."))])
    rec = cliente.post("/ia/recomendar", json={"motivo": "alerta", "insumo_id": "INS-01"}).json()
    assert rec["explicacion_fuente"] == "plantilla"
    assert rec["aviso"] and "123456" not in rec["explicacion"]


def test_insumo_inexistente_404_y_estado_invalido(cliente, cadena_fake):
    _usar(cadena_fake)
    r = cliente.post("/ia/recomendar", json={"motivo": "manual", "insumo_id": "INS-99"})
    assert r.status_code == 404
    assert cliente.get("/recomendaciones", params={"estado": "x"}).status_code == 422
    assert cliente.get("/recomendaciones/999").status_code == 404


def _crear(cliente, cadena):
    _usar(cadena)
    return cliente.post("/ia/recomendar", json={"motivo": "manual", "insumo_id": "INS-01"}).json()


def test_aprobar_audita_y_no_toca_inventario_ni_precios(cliente, cadena_fake, rec_db):
    rec = _crear(cliente, cadena_fake)
    antes = (
        rec_db.execute(text("SELECT count(*) FROM movimiento_inventario")).scalar(),
        rec_db.execute(text("SELECT count(*) FROM precio_insumo")).scalar(),
    )
    r = cliente.post(f"/recomendaciones/{rec['id']}/decision",
                     json={"accion": "aprobar", "quien": "admin@valle"})
    assert r.status_code == 200
    out = r.json()
    assert out["estado"] == "aprobada" and out["decidida_por"] == "admin@valle"
    assert out["resultado"] == {"cantidad": rec["ia"]["cantidad"], "costo": rec["ia"]["costo"]}
    assert [a["accion"] for a in out["auditoria"]] == ["crear", "aprobar"]
    rec_db.expire_all()
    despues = (
        rec_db.execute(text("SELECT count(*) FROM movimiento_inventario")).scalar(),
        rec_db.execute(text("SELECT count(*) FROM precio_insumo")).scalar(),
    )
    assert antes == despues
    # no se decide dos veces
    r2 = cliente.post(f"/recomendaciones/{rec['id']}/decision", json={"accion": "rechazar"})
    assert r2.status_code == 409


def test_editar_exige_cambios_y_los_guarda(cliente, cadena_fake):
    rec = _crear(cliente, cadena_fake)
    url = f"/recomendaciones/{rec['id']}/decision"
    assert cliente.post(url, json={"accion": "editar"}).status_code == 422
    assert cliente.post(url, json={"accion": "editar", "cambios": {"cantidad": "-5"}}).status_code == 422
    r = cliente.post(url, json={"accion": "editar", "cambios": {"cantidad": "4000"}})
    out = r.json()
    assert out["estado"] == "editada" and out["cambios"] == {"cantidad": "4000"}
    assert out["resultado"]["cantidad"] == "4000.0" and D(out["resultado"]["costo"]) > 0
    assert out["auditoria"][-1]["cambios"] == {"cantidad": "4000"}
    assert out["decidida_por"] == "admin"


def test_rechazar(cliente, cadena_fake):
    rec = _crear(cliente, cadena_fake)
    out = cliente.post(f"/recomendaciones/{rec['id']}/decision", json={"accion": "rechazar"}).json()
    assert out["estado"] == "rechazada"
    abiertas = cliente.get("/recomendaciones", params={"estado": "propuesta"}).json()
    assert rec["id"] not in [x["id"] for x in abiertas]
