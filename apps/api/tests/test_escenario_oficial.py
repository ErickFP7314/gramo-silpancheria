"""Escenario oficial del jurado (evals/escenario_oficial.json).

Hoy cubre costos y márgenes antes y después del alza de la carne (F01/F02). Los TODO marcados
con pytest.skip pertenecen a F04 (descuento de inventario y alertas): al implementarlos,
quitar el skip y completar el cuerpo; este archivo es la prueba que manda.
"""
import json
from decimal import Decimal

import pytest
from conftest import RAIZ_REPO
from fastapi.testclient import TestClient

from cba.main import app

ESCENARIO = json.loads((RAIZ_REPO / "evals" / "escenario_oficial.json").read_text("utf-8"))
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


# --- F04: pendientes (clave para que el archivo crezca) ---------------------------------


def test_tres_pedidos_en_paralelo_dejan_el_stock_final():
    pytest.skip("TODO F04: crear PED-101..103 en hilos paralelos y comparar con "
                "esperado.stock_final (INS-01=440, INS-11=500, 13 insumos)")


def test_alertas_de_stock_minimo_exactas():
    pytest.skip("TODO F04: exactamente INS-01 e INS-11; ninguna de alertas_que_NO_deben_aparecer")


def test_envases_descontados_y_enrutamiento():
    pytest.skip("TODO F04: 8 envases INS-13 (solo platos para llevar) y comandas por área")


def test_totales_de_pedido():
    pytest.skip("TODO F04: totales PED-101=208, PED-102=216, PED-103=80")


def test_recomendacion_propuesta_para_ins_01_o_ins_11():
    pytest.skip("TODO F08/F09: al menos una recomendación 'propuesta' para INS-01 y/o INS-11")
