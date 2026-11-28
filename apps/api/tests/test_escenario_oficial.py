"""Escenario oficial del jurado (evals/escenario_oficial.json). Es la prueba que manda.

Paso 1: alza de la carne 48 -> 56 Bs/kg registrada en vivo (POST /precios).
Paso 2: PED-101, PED-102 y PED-103 llegan A LA VEZ (un hilo y un cliente por pedido,
liberados con una barrera) contra la base real. Se verifican stock final de los 13
insumos, alertas exactas, envases, enrutamiento, totales, costos y márgenes, y que repetir
todo desde cero da siempre lo mismo. La recomendación (F08/F09) queda pendiente.
"""
from decimal import Decimal

import pytest
from ayuda_pedidos import ESCENARIO, correr_escenario, sembrar_desde_cero
from fastapi.testclient import TestClient

from cba import inventario
from cba.main import app

ESPERADO = ESCENARIO["esperado"]
PASO_PRECIO = ESCENARIO["pasos"][0]


@pytest.fixture
def cliente(db_sembrada):
    return TestClient(app)


def _costos(cliente):
    return {f["producto_id"]: f for f in cliente.get("/costos").json()}


def test_precondicion_carne_vigente_antes_del_alza(cliente):
    assert PASO_PRECIO["precio_anterior_bs_kg"] == "48.00"
    # 0.0480 Bs/g: costo de PROD-01 con carne a 48 Bs/kg
    assert _costos(cliente)["PROD-01"]["costo"] == "11.40"


def test_costos_y_margenes_antes_y_despues_del_alza(cliente):
    antes = _costos(cliente)
    r = cliente.post("/precios", json={
        "insumo_id": PASO_PRECIO["id_insumo"],
        "proveedor_id": PASO_PRECIO["id_proveedor"],
        "precio": PASO_PRECIO["precio_nuevo_bs_kg"],
        "unidad_precio": "Bs/kg",
    })
    assert r.status_code == 201
    assert Decimal(r.json()["precio_unitario"]) == Decimal(PASO_PRECIO["precio_nuevo_bs_g"])
    despues = _costos(cliente)
    for producto, esp in ESPERADO["costos_bs"].items():
        assert antes[producto]["costo"] == esp["antes"], producto
        assert antes[producto]["margen"] == esp["margen_antes_pct"], producto
        assert despues[producto]["costo"] == esp["despues"], producto
        assert despues[producto]["margen"] == esp["margen_despues_pct"], producto


def test_trampa_9545_y_10425_se_redondean_solo_al_presentar(cliente):
    antes = _costos(cliente)["PROD-03"]
    assert antes["costo_exacto"] == "9.545" and antes["costo"] == "9.55"
    cliente.post("/precios", json={"insumo_id": "INS-01", "proveedor_id": "PROV-01",
                                   "precio": "56.00", "unidad_precio": "Bs/kg"})
    despues = _costos(cliente)["PROD-03"]
    assert despues["costo_exacto"] == "10.425" and despues["costo"] == "10.43"


def test_el_paquete_trae_13_insumos_y_ph04_no_es_vigente(db_sembrada):
    from cba import catalogo, compras

    assert len(catalogo.listar_insumos(db_sembrada)) == 13
    assert compras.precio_vigente(db_sembrada, "INS-01") == Decimal("0.0480")


# --- F04/F03/F05: los tres pedidos simultáneos -------------------------------------------


@pytest.fixture
def escenario(cliente):
    """Corre los pasos 1 y 2. Devuelve las respuestas de POST /pedidos por id del escenario."""
    respuestas = correr_escenario()
    for pid, r in respuestas.items():
        assert r.status_code == 201, (pid, r.text)
    return respuestas


def _saldos(cliente) -> dict[str, Decimal]:
    filas = cliente.get("/api/inventario/saldos").json()
    return {s["insumo_id"]: Decimal(s["cantidad"]) for s in filas}


def test_tres_pedidos_en_paralelo_dejan_el_stock_final(cliente, escenario, db_sembrada):
    saldos = _saldos(cliente)
    esperado = {k: Decimal(v) for k, v in ESPERADO["stock_final"].items()}
    assert len(saldos) == 13
    assert saldos == esperado  # INS-01 = 440, INS-11 = 500, INS-13 = 92, ...
    db_sembrada.expire_all()
    for insumo_id, cantidad in esperado.items():  # el saldo cuadra con el kardex
        assert inventario.saldo_por_kardex(db_sembrada, insumo_id) == cantidad, insumo_id
    # numeración del caso oficial: la historia termina en PED-100
    assert sorted(r.json()["id"] for r in escenario.values()) == [101, 102, 103]


def test_alertas_de_stock_minimo_exactas(cliente, escenario):
    abiertas = cliente.get("/api/alertas?abiertas=true").json()
    insumos = sorted(a["insumo_id"] for a in abiertas)
    assert insumos == sorted(ESPERADO["alertas_stock_minimo"])  # INS-01 e INS-11
    assert not set(insumos) & set(ESPERADO["alertas_que_NO_deben_aparecer"])
    todas = cliente.get("/api/alertas").json()
    assert len(todas) == 2  # sin duplicados ni alertas que se abrieron y cerraron
    por_insumo = {a["insumo_id"]: a for a in abiertas}
    assert por_insumo["INS-01"]["cantidad"] == "440" and por_insumo["INS-01"]["minimo"] == "1500"
    assert por_insumo["INS-11"]["cantidad"] == "500" and por_insumo["INS-11"]["minimo"] == "2000"


def test_envases_descontados_y_enrutamiento(cliente, escenario):
    # 8 envases: solo los 8 platos para llevar de PED-102 (las 2 sodas no llevan)
    kardex = cliente.get("/api/inventario/kardex?insumo=INS-13").json()
    consumo_envases = sum(Decimal(m["cantidad"]) for m in kardex if m["tipo"] == "envase")
    # el número real depende del orden de llegada; la referencia es el código asignado
    llevar = escenario["PED-102"].json()["codigo"]
    assert [m["referencia"] for m in kardex if m["tipo"] == "envase"] == [llevar]
    assert -consumo_envases == ESPERADO["envases_descontados"] == 8
    envases = {pid: r.json()["envases"] for pid, r in escenario.items()}
    assert envases == {"PED-101": 0, "PED-102": 8, "PED-103": 0}

    numero_a_escenario = {r.json()["id"]: pid for pid, r in escenario.items()}
    for area, esperado in ESPERADO["enrutamiento"].items():
        comandas = cliente.get(f"/api/comandas?area={area.lower()}").json()
        obtenido = {
            numero_a_escenario[c["pedido_id"]]: {
                i["producto_id"]: i["cantidad"] for i in c["items"]
            }
            for c in comandas
        }
        assert obtenido == esperado, area
        for c in comandas:
            es_102 = numero_a_escenario[c["pedido_id"]] == "PED-102"
            debe = 8 if (area == "Cocina" and es_102) else 0
            assert c["envases"] == debe


def test_totales_de_pedido(escenario):
    totales = {pid: r.json()["total"] for pid, r in escenario.items()}
    assert totales == ESPERADO["totales_pedido_bs"]  # 208.00, 216.00, 80.00


def test_costos_y_margenes_vigentes_despues_de_los_pedidos(cliente, escenario):
    costos = _costos(cliente)
    for producto, esp in ESPERADO["costos_bs"].items():
        assert costos[producto]["costo"] == esp["despues"], producto
        assert costos[producto]["margen"] == esp["margen_despues_pct"], producto


def _foto(cliente, respuestas) -> dict:
    numero_a_escenario = {r.json()["id"]: pid for pid, r in respuestas.items()}
    rutas = {}
    for area in ("cocina", "barra"):
        for c in cliente.get(f"/api/comandas?area={area}").json():
            rutas[(area, numero_a_escenario[c["pedido_id"]])] = sorted(
                (i["producto_id"], i["cantidad"]) for i in c["items"]
            )
    return {
        "saldos": {k: str(v) for k, v in _saldos(cliente).items()},
        "alertas": sorted(
            (a["insumo_id"], a["cantidad"]) for a in cliente.get("/api/alertas").json()
        ),
        "totales": {pid: r.json()["total"] for pid, r in respuestas.items()},
        "rutas": rutas,
    }


def test_el_escenario_repetido_desde_cero_da_siempre_lo_mismo(db):
    """Cinco rondas de tres pedidos simultáneos desde el estado inicial: resultados idénticos
    entre sí y al resultado esperado (el mismo que en serie)."""
    cliente = TestClient(app)
    fotos = []
    for ronda in range(5):
        sembrar_desde_cero()
        respuestas = correr_escenario(prefijo=f"ronda{ronda}")
        assert all(r.status_code == 201 for r in respuestas.values())
        fotos.append(_foto(cliente, respuestas))
    assert all(f == fotos[0] for f in fotos)
    assert fotos[0]["saldos"] == {k: str(Decimal(v)) for k, v in ESPERADO["stock_final"].items()}
    assert fotos[0]["alertas"] == [("INS-01", "440"), ("INS-11", "500")]


def test_recomendacion_propuesta_para_ins_01_o_ins_11(cliente, escenario):
    """Tras el alza y los tres pedidos, el admin ve una recomendación 'propuesta' (no
    aplicada) con su comparación contra la regla tradicional. Se usa la plantilla
    determinista (sin red); proponer no toca inventario ni precios."""
    from cba.ia.http.recomendaciones import get_cadena
    from cba.ia.infra.llm import PlantillaLlm

    saldos_antes = _saldos(cliente)
    costos_antes = _costos(cliente)
    app.dependency_overrides[get_cadena] = lambda: [PlantillaLlm()]
    try:
        r = cliente.post("/api/ia/recomendar", json={"motivo": "alerta", "insumo_id": "INS-01"})
    finally:
        app.dependency_overrides.pop(get_cadena, None)
    assert r.status_code == 201, r.text
    rec = r.json()
    assert rec["estado"] == "propuesta" and rec["insumo_id"] in ESPERADO["alertas_stock_minimo"]
    assert Decimal(rec["stock"]) == Decimal("440")  # el stock que dejó el escenario
    assert rec["regla"]["cantidad"] and rec["ia"]["cantidad"]  # comparación con la regla
    assert rec["explicacion"]
    propuestas = cliente.get("/api/recomendaciones", params={"estado": "propuesta"}).json()
    assert {x["insumo_id"] for x in propuestas} & {"INS-01", "INS-11"}
    assert _saldos(cliente) == saldos_antes and _costos(cliente) == costos_antes
