"""F08: pronóstico, necesidades por insumo, compra recomendada y endpoint."""
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from cba.ia.application.servicio import sugerir_compra
from cba.ia.domain.compra import (
    compra_recomendada,
    necesidades_por_insumo,
    opciones_precio,
)
from cba.ia.infra.csv_oficial import contexto_desde_csv
from cba.main import app
from cba.shared.errores import ErrorDeDominio

D = Decimal


@pytest.fixture(scope="module")
def ctx():
    return contexto_desde_csv()[0]


# --- necesidades por insumo -------------------------------------------------------------


def test_explosion_de_recetas_12_3_8_da_3160_g_de_carne(ctx):
    platos = {"PROD-01": [D("12")], "PROD-02": [D("3")], "PROD-03": [D("8")]}
    # 12x140 + 3x200 + 8x110
    assert necesidades_por_insumo(platos, ctx.recetas)["INS-01"] == [D("3160")]


# --- compra recomendada -----------------------------------------------------------------


def test_compra_es_demanda_mas_minimo_menos_stock():
    c = compra_recomendada(D("440"), D("1500"), [D("1000"), D("1000"), D("1000")], 3)
    assert c.cantidad == D("4060")  # 3000 + 1500 - 440
    assert not c.limitada_por_vida_util


def test_compra_nunca_es_negativa_y_respeta_el_minimo():
    c = compra_recomendada(D("9000"), D("1500"), [D("1000")] * 3, 3)
    assert c.cantidad == D("0")
    c2 = compra_recomendada(D("100"), D("1500"), [D("0")] * 3, 3)
    assert D("100") + c2.cantidad >= D("1500")


def test_tope_por_vida_util_de_la_carne_3_dias():
    demanda = [D("1000")] * 5
    c = compra_recomendada(D("0"), D("500"), demanda, 5, vida_util_dias=3)
    assert c.limitada_por_vida_util
    assert c.cantidad == D("3500")  # 3 dias x 1000 + minimo 500
    assert c.cantidad < D("5500")  # sin tope habria sido 5 dias + minimo


def test_horizonte_corto_exige_pronostico_suficiente():
    with pytest.raises(ValueError):
        compra_recomendada(D("0"), D("1"), [D("1")], 3)


# --- sugerencia (función de aplicación pura) --------------------------------------------


def test_sugerencia_carne_440_g(ctx):
    s = sugerir_compra(ctx, "INS-01", D("440"))
    assert s.trad_cantidad == D("2560")
    assert s.ia_cantidad > 0
    assert D("440") + s.ia_cantidad >= s.stock_minimo  # respeta el mínimo
    # la compra no excede lo que se consumirá en la vida útil (3 días) + mínimo
    assert s.vida_util == 3
    assert s.tope_vida_util is not None and s.ia_cantidad <= s.tope_vida_util
    assert s.ia_costo == s.ia_cantidad * D("0.0480")
    assert s.trad_costo == D("2560") * D("0.0480")


def test_pronostico_tiene_forma_y_orden_de_intervalo(ctx):
    s = sugerir_compra(ctx, "INS-01", D("440"))
    assert set(s.pronostico_platos) == {"PROD-01", "PROD-02", "PROD-03"}
    for pts in s.pronostico_platos.values():
        assert len(pts) == s.horizonte_dias == 3
        assert all(p.bajo <= p.valor <= p.alto and p.valor >= 0 for p in pts)
    assert [f for f, _ in s.demanda_diaria] == sorted(f for f, _ in s.demanda_diaria)


def test_misma_entrada_misma_salida(ctx):
    a = sugerir_compra(ctx, "INS-11", D("500"))
    b = sugerir_compra(ctx, "INS-11", D("500"))
    assert a.ia_cantidad == b.ia_cantidad


def test_insumo_desconocido(ctx):
    with pytest.raises(ErrorDeDominio) as e:
        sugerir_compra(ctx, "INS-99", D("1"))
    assert e.value.status == 404


# --- opciones de precio -----------------------------------------------------------------


def test_opciones_precio_prod01_tras_el_alza():
    # Costo 11.40 -> 12.52 con precio 28: margen 59.3 % -> 55.3 %
    ops = opciones_precio(D("28.00"), D("11.40"), D("12.52"))
    por = {o.clave: o for o in ops}
    assert por["mantener"].precio == D("28.00")
    assert por["recuperar_margen"].precio == D("31.00")
    assert por["intermedio"].precio == D("29.50")
    previo = (D("28") - D("11.40")) * 100 / D("28")
    assert por["recuperar_margen"].margen_pct >= previo
    assert por["mantener"].margen_pct < previo
    precios = [o.precio for o in ops]
    assert precios == sorted(precios)


def test_sin_alza_solo_queda_mantener():
    ops = opciones_precio(D("10.00"), D("3.60"), D("3.60"))
    assert [o.clave for o in ops] == ["mantener"]


# --- endpoint ---------------------------------------------------------------------------


@pytest.fixture
def cliente(db_sembrada):
    return TestClient(app)


@pytest.mark.parametrize("ruta", ["/ia/compra-sugerida", "/api/ia/compra-sugerida"])
def test_endpoint_carne_con_stock_explicito(cliente, ruta):
    r = cliente.get(ruta, params={"insumo": "INS-01", "stock": "440"})
    assert r.status_code == 200
    j = r.json()
    assert j["origen_datos"] == "sintetico"
    assert j["ia"]["estado"] == "propuesta"
    assert j["tradicional"]["cantidad"] == "2560.0"
    assert j["tradicional"]["costo_bs"] == "122.88"
    assert isinstance(j["ia"]["cantidad"], str) and Decimal(j["ia"]["cantidad"]) > 0
    assert j["diferencia_cantidad"] == str(
        Decimal(j["ia"]["cantidad"]) - Decimal(j["tradicional"]["cantidad"])
    )
    assert set(j["pronostico_platos"]) == {"PROD-01", "PROD-02", "PROD-03"}


def test_endpoint_usa_el_stock_de_apertura_si_no_se_da(cliente):
    j = cliente.get("/ia/compra-sugerida", params={"insumo": "INS-01"}).json()
    assert j["stock_actual"] == "2500.0"
    assert j["tradicional"]["cantidad"] == "0.0"  # 2500 g >= mínimo 1500 g


def test_endpoint_naranja_500_g(cliente):
    j = cliente.get("/ia/compra-sugerida", params={"insumo": "INS-11", "stock": "500"}).json()
    assert j["tradicional"]["cantidad"] == "3500.0"
    assert j["ia"]["vida_util_dias"] == 7


def test_endpoint_alza_hipotetica_devuelve_opciones_de_precio(cliente):
    j = cliente.get(
        "/ia/compra-sugerida",
        params={"insumo": "INS-01", "stock": "440", "precio_nuevo": "56", "unidad_precio": "Bs/kg"},
    ).json()
    por = {p["producto_id"]: p for p in j["opciones_precio"]}
    assert set(por) == {"PROD-01", "PROD-02", "PROD-03"}
    claves = [o["opcion"] for o in por["PROD-01"]["opciones"]]
    assert claves[0] == "mantener" and "recuperar_margen" in claves
    assert por["PROD-01"]["opciones"][0]["margen_pct"] == "55.3"


def test_endpoint_insumo_inexistente(cliente):
    r = cliente.get("/ia/compra-sugerida", params={"insumo": "INS-99"})
    assert r.status_code == 404
    assert r.json()["error"]["codigo"] == "insumo_desconocido"
