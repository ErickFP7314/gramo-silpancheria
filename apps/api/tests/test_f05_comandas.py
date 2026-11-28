"""F05 (lado API): comandas por área, estados, outbox y SSE con Last-Event-ID y latido.

El SSE se prueba contra un uvicorn real en un hilo (TestClient no sirve para flujos
infinitos). Las pantallas /cocina y /barra las prueba Playwright en apps/web.
"""
import uuid

import pytest
from ayuda_pedidos import LectorSSE, servidor_real
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from cba import comandas, pedidos
from cba.comandas.domain.estados import es_siguiente, menos_avanzado, normalizar
from cba.main import app
from cba.shared.config import Settings, get_settings
from cba.shared.db import get_engine

MESA = {"modalidad": "mesa", "mesa": 3, "items": [
    {"producto_id": "PROD-01", "cantidad": 6}, {"producto_id": "PROD-04", "cantidad": 4}]}
LLEVAR = {"modalidad": "llevar", "items": [
    {"producto_id": "PROD-01", "cantidad": 4}, {"producto_id": "PROD-03", "cantidad": 4},
    {"producto_id": "PROD-05", "cantidad": 2}]}


@pytest.fixture
def cliente(db_sembrada):
    return TestClient(app)


def _pedido(cliente, cuerpo=MESA, clave=None):
    r = cliente.post("/api/pedidos", json=cuerpo,
                     headers={"Idempotency-Key": clave or str(uuid.uuid4())})
    assert r.status_code == 201, r.text
    return r.json()


def _outbox(db) -> list[tuple[int, str, str]]:
    filas = db.execute(text("SELECT id, tipo, canal FROM evento_outbox ORDER BY id")).all()
    db.rollback()
    return [tuple(f) for f in filas]


# --- dominio puro -----------------------------------------------------------------------


def test_transiciones_de_uno_en_uno():
    assert es_siguiente("pendiente", "en_preparacion")
    assert es_siguiente("en_preparacion", "listo")
    assert es_siguiente("listo", "entregado")
    assert not es_siguiente("pendiente", "listo")
    assert not es_siguiente("listo", "pendiente")
    assert not es_siguiente("entregado", "entregado")
    assert normalizar("En preparación") == "en_preparacion"
    assert normalizar("Listo") == "listo" and normalizar("cancelada") is None
    assert menos_avanzado(["listo", "en_preparacion", "cancelada"]) == "en_preparacion"


# --- comandas por HTTP ---------------------------------------------------------------------


def test_un_pedido_genera_comandas_separadas_por_area(cliente):
    p = _pedido(cliente, LLEVAR)
    cocina = cliente.get("/api/comandas?area=cocina").json()
    barra = cliente.get("/api/comandas", params={"area": "barra"}).json()
    assert len(cocina) == 1 and len(barra) == 1
    c, b = cocina[0], barra[0]
    assert c == c | {"pedido_id": p["id"], "area": "cocina", "estado": "pendiente",
                     "modalidad": "llevar", "mesa": None, "envases": 8}
    assert c["items"] == [
        {"producto_id": "PROD-01", "nombre": "Silpancho Clásico Cochabambino", "cantidad": 4},
        {"producto_id": "PROD-03", "nombre": "Trancapecho (Silpancho en Pan)", "cantidad": 4},
    ]
    assert b["envases"] == 0 and [i["producto_id"] for i in b["items"]] == ["PROD-05"]
    assert c["creado_en"].endswith("-04:00")
    assert len(cliente.get("/comandas").json()) == 2  # sin área: ambas


def test_pedido_solo_de_bebidas_no_genera_comanda_de_cocina(cliente):
    _pedido(cliente, {"modalidad": "llevar", "items": [{"producto_id": "PROD-04", "cantidad": 1}]})
    assert cliente.get("/api/comandas?area=cocina").json() == []
    assert len(cliente.get("/api/comandas?area=barra").json()) == 1


def test_estados_avanzan_de_uno_en_uno_y_el_pedido_refleja_el_menos_avanzado(cliente):
    p = _pedido(cliente)
    cocina = cliente.get("/api/comandas?area=cocina").json()[0]
    barra = cliente.get("/api/comandas?area=barra").json()[0]
    r = cliente.patch(f"/api/comandas/{cocina['id']}", json={"estado": "en_preparacion"})
    assert r.status_code == 200 and r.json()["estado"] == "en_preparacion"
    assert cliente.get(f"/api/pedidos/{p['id']}").json()["estado"] == "pendiente"  # barra
    for estado in ("en_preparacion", "listo"):
        cliente.patch(f"/api/comandas/{barra['id']}", json={"estado": estado})
    assert cliente.get(f"/api/pedidos/{p['id']}").json()["estado"] == "en_preparacion"
    assert cliente.patch(f"/api/comandas/{cocina['id']}", json={"estado": "listo"}).json()[
        "estado"] == "listo"
    assert cliente.get(f"/api/pedidos/{p['id']}").json()["estado"] == "listo"
    r = cliente.patch(f"/comandas/{barra['id']}", json={"estado": "entregado"})
    assert r.json()["estado"] == "entregado"
    # una entregada sale de la lista de abiertas
    assert cliente.get("/api/comandas?area=barra").json() == []
    assert len(cliente.get("/api/comandas?area=cocina").json()) == 1


def test_saltar_o_retroceder_responde_409_y_repetir_es_seguro(cliente):
    _pedido(cliente)
    c = cliente.get("/api/comandas?area=cocina").json()[0]
    r = cliente.patch(f"/api/comandas/{c['id']}", json={"estado": "listo"})
    assert r.status_code == 409
    assert r.json()["error"] == {"codigo": "transicion_invalida",
                                 "mensaje": "No se puede pasar de 'pendiente' a 'listo'.",
                                 "detalle": {"de": "pendiente", "a": "listo"}}
    cliente.patch(f"/api/comandas/{c['id']}", json={"estado": "en_preparacion"})
    assert cliente.patch(f"/api/comandas/{c['id']}",
                         json={"estado": "pendiente"}).status_code == 409
    repetido = cliente.patch(f"/api/comandas/{c['id']}", json={"estado": "en_preparacion"})
    assert repetido.status_code == 200 and repetido.json()["estado"] == "en_preparacion"


def test_estado_o_comanda_inexistentes(cliente):
    _pedido(cliente)
    c = cliente.get("/api/comandas?area=cocina").json()[0]
    r = cliente.patch(f"/api/comandas/{c['id']}", json={"estado": "volando"})
    assert r.status_code == 422 and r.json()["error"]["codigo"] == "estado_invalido"
    r = cliente.patch("/api/comandas/9999", json={"estado": "listo"})
    assert r.status_code == 404 and r.json()["error"]["codigo"] == "comanda_no_encontrada"
    r = cliente.get("/api/comandas?area=salon")
    assert r.status_code == 422 and r.json()["error"]["codigo"] == "area_invalida"


def test_cancelar_pedido_cancela_sus_comandas_abiertas(cliente, db_sembrada):
    p = _pedido(cliente)
    cliente.post(f"/api/pedidos/{p['id']}/cancelar")
    assert cliente.get("/api/comandas").json() == []
    tipos = [(t, canal) for _, t, canal in _outbox(db_sembrada)][-2:]
    assert tipos == [("comanda.estado", "comandas.cocina"), ("comanda.estado", "comandas.barra")]


# --- outbox ----------------------------------------------------------------------------------


def test_cada_cambio_deja_su_evento_en_el_outbox_en_orden(cliente, db_sembrada):
    _pedido(cliente)
    c = cliente.get("/api/comandas?area=cocina").json()[0]
    cliente.patch(f"/api/comandas/{c['id']}", json={"estado": "en_preparacion"})
    cliente.patch(f"/api/comandas/{c['id']}", json={"estado": "en_preparacion"})  # no-op
    eventos = _outbox(db_sembrada)
    assert [(t, canal) for _, t, canal in eventos] == [
        ("alerta.creada", "alertas"),  # la naranja cruza su mínimo (3500 -> 1500)
        ("comanda.creada", "comandas.cocina"),
        ("comanda.creada", "comandas.barra"),
        ("comanda.estado", "comandas.cocina"),
    ]
    ids = [i for i, _, _ in eventos]
    assert ids == sorted(ids)
    payload = db_sembrada.execute(text(
        "SELECT payload FROM evento_outbox WHERE tipo = 'comanda.estado'")).scalar()
    db_sembrada.rollback()
    assert payload == cliente.get("/api/comandas?area=cocina").json()[0]  # la comanda completa


def test_si_la_transaccion_se_revierte_no_queda_evento_ni_comanda(db_sembrada):
    with Session(get_engine()) as s:
        pedidos.crear_pedido(s, idempotency_key="revertido", modalidad="mesa", mesa=1,
                             items=[("PROD-01", 1)])
        s.rollback()
    assert _outbox(db_sembrada) == []
    assert comandas.listar_abiertas(db_sembrada) == []


# --- SSE contra un servidor real -------------------------------------------------------------


@pytest.fixture
def sse_rapido(monkeypatch):
    """Latido y lectura del outbox rápidos para que la prueba dure poco."""
    cfg = get_settings()
    monkeypatch.setattr(cfg, "sse_heartbeat_s", 0.3)
    monkeypatch.setattr(cfg, "sse_poll_s", 0.05)
    return cfg


def test_valores_por_defecto_del_sse():
    cfg = Settings()
    assert cfg.sse_heartbeat_s == 15 and cfg.sse_retry_ms == 2000


def test_sse_entrega_comanda_creada_solo_al_area_y_con_cabeceras(cliente, sse_rapido):
    with servidor_real() as base:
        with LectorSSE(f"{base}/api/comandas/stream?area=cocina") as cocina, \
                LectorSSE(f"{base}/comandas/stream?area=barra") as barra:
            p = _pedido(cliente, LLEVAR)
            assert cocina.esperar(lambda r: r.de_tipo("comanda.creada"))
            assert barra.esperar(lambda r: r.de_tipo("comanda.creada"))
        c = cocina.de_tipo("comanda.creada")
        assert len(c) == 1 and c[0]["pedido_id"] == p["id"] and c[0]["area"] == "cocina"
        assert c[0]["envases"] == 8 and len(c[0]["items"]) == 2
        b = barra.de_tipo("comanda.creada")
        assert len(b) == 1 and b[0]["area"] == "barra"
        h = cocina.cabeceras
        assert h["content-type"].startswith("text/event-stream")
        assert h["cache-control"] == "no-cache" and h["x-accel-buffering"] == "no"
        assert "retry: 2000" in cocina.lineas  # el navegador reintenta a los 2 s
        assert "event: comanda.creada" in cocina.lineas  # formato del contrato


def test_sse_cambio_de_estado_y_latido(cliente, sse_rapido):
    _pedido(cliente)
    comanda = cliente.get("/api/comandas?area=cocina").json()[0]
    with servidor_real() as base:
        with LectorSSE(f"{base}/api/comandas/stream?area=cocina") as lector:
            cliente.patch(f"/api/comandas/{comanda['id']}", json={"estado": "en_preparacion"})
            assert lector.esperar(lambda r: r.de_tipo("comanda.estado"))
            assert lector.esperar(lambda r: r.lineas.count(": latido") >= 2, max_s=3)
        evento = lector.de_tipo("comanda.estado")[0]
        assert evento["id"] == comanda["id"] and evento["estado"] == "en_preparacion"
        assert not lector.de_tipo("comanda.creada")  # sin Last-Event-ID: solo lo nuevo


def test_sse_reconexion_con_last_event_id_reenvia_lo_perdido(cliente, sse_rapido):
    _pedido(cliente, clave="a")
    _pedido(cliente, LLEVAR, clave="b")
    with servidor_real() as base:
        with LectorSSE(f"{base}/api/comandas/stream?area=cocina",
                       headers={"Last-Event-ID": "0"}) as todo:
            assert todo.esperar(lambda r: len(r.de_tipo("comanda.creada")) == 2)
        primero = todo.de_tipo("comanda.creada")[0]
        with LectorSSE(f"{base}/api/comandas/stream?area=cocina",
                       headers={"Last-Event-ID": str(primero["_id"])}) as resto:
            assert resto.esperar(lambda r: r.de_tipo("comanda.creada"))
        perdidos = resto.de_tipo("comanda.creada")
        assert [e["pedido_id"] for e in perdidos] == [102]
        assert all(e["_id"] > primero["_id"] for e in perdidos)


def test_sse_de_alertas_anuncia_alerta_creada(cliente, sse_rapido):
    with servidor_real() as base:
        with LectorSSE(f"{base}/api/alertas/stream") as lector:
            _pedido(cliente)  # 6 silpanchos + 4 jugos: la naranja queda en 1500 < 2000
            assert lector.esperar(lambda r: r.de_tipo("alerta.creada"))
        alerta = lector.de_tipo("alerta.creada")[0]
        assert alerta == alerta | {"insumo_id": "INS-11", "cantidad": "1500", "minimo": "2000",
                                   "abierta": True}
        assert lector.cabeceras["x-accel-buffering"] == "no"
