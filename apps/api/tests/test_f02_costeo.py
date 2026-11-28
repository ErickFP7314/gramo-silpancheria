"""F02: motor de costeo. Dominio sin base; casos de uso y endpoints con Postgres real."""
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from hypothesis import given
from hypothesis import strategies as st
from sqlalchemy import text

from cba import costeo
from cba.costeo.domain.calculo import PrecioFaltante, costo_receta, margen_pct
from cba.main import app
from cba.shared.dinero import q1, q2
from cba.shared.errores import ErrorDeDominio
from cba.shared.unidades import precio_a_unidad_base

D = Decimal


# --- dominio puro -----------------------------------------------------------------------


def test_costo_receta_es_suma_exacta():
    precios = {"A": D("0.056"), "B": D("0.008")}
    assert costo_receta([("A", D("110")), ("B", D("60"))], precios) == D("6.640")


def test_prod03_9545_se_presenta_9_55_y_10425_se_presenta_10_43():
    assert q2(D("9.545")) == D("9.55")
    assert q2(D("10.425")) == D("10.43")
    # round() de Python daria 9.54: por eso no se usa
    assert round(9.545, 2) == 9.54


def test_margen_exacto_y_presentado():
    m = margen_pct(D("22"), D("10.425"))
    assert q1(m) == D("52.6")
    assert q1(margen_pct(D("28"), D("11.40"))) == D("59.3")


def test_insumo_sin_precio_falla_con_mensaje():
    with pytest.raises(PrecioFaltante, match="INS-X"):
        costo_receta([("INS-X", D("1"))], {})


def test_margen_con_precio_cero_es_error():
    with pytest.raises(ValueError):
        margen_pct(D("0"), D("1"))


@given(
    cantidades=st.lists(st.integers(1, 5000), min_size=1, max_size=8),
    precios=st.lists(st.integers(1, 99999), min_size=8, max_size=8),
)
def test_costo_no_depende_del_orden_ni_pierde_centavos(cantidades, precios):
    lineas = [(f"I{i}", D(c)) for i, c in enumerate(cantidades)]
    mapa = {f"I{i}": D(p) / D(10000) for i, p in enumerate(precios)}
    esperado = sum((D(c) * mapa[f"I{i}"] for i, c in enumerate(cantidades)), D(0))
    assert costo_receta(lineas, mapa) == esperado
    assert costo_receta(list(reversed(lineas)), mapa) == esperado


def test_conversion_de_unidades_en_el_borde():
    assert precio_a_unidad_base("56.00", "Bs/kg", "g") == D("0.056")
    assert precio_a_unidad_base("16", "Bs/L", "ml") == D("0.016")
    assert precio_a_unidad_base("0.9", "Bs/u", "unid") == D("0.9")
    with pytest.raises(ErrorDeDominio, match="no sirve"):
        precio_a_unidad_base("5", "Bs/kg", "unid")
    with pytest.raises(ErrorDeDominio):
        precio_a_unidad_base("5", "Bs/galon", "g")
    with pytest.raises(TypeError):
        precio_a_unidad_base(56.0, "Bs/kg", "g")


# --- casos de uso con base ---------------------------------------------------------------


def test_tabla_margenes_antes_del_alza(db_sembrada):
    filas = {f.producto_id: f for f in costeo.tabla_margenes(db_sembrada)}
    assert q2(filas["PROD-01"].costo) == D("11.40")
    assert filas["PROD-03"].costo == D("9.545")  # exacto, sin redondear
    assert q2(filas["PROD-03"].costo) == D("9.55")
    assert q1(filas["PROD-03"].margen_pct) == D("56.6")
    assert q2(filas["PROD-04"].costo) == D("3.60")
    assert q2(filas["PROD-05"].costo) == D("4.50")


def test_registrar_precio_recalcula_y_guarda_antes_y_despues(db_sembrada):
    db = db_sembrada
    r = costeo.registrar_precio_y_recalcular(
        db, insumo_id="INS-01", proveedor_id="PROV-01", precio=D("56.00"),
        unidad_precio="Bs/kg", registrado_por="admin",
    )
    assert r.precio_unitario == D("0.056")
    assert {a.antes.producto_id for a in r.afectados} == {"PROD-01", "PROD-02", "PROD-03"}
    p3 = next(a for a in r.afectados if a.antes.producto_id == "PROD-03")
    assert (p3.antes.costo, p3.despues.costo) == (D("9.545"), D("10.425"))
    db.commit()
    guardado = db.execute(
        text("SELECT costo_antes, costo_despues FROM costeo_cambio WHERE producto_id='PROD-03'")
    ).one()
    assert (guardado.costo_antes, guardado.costo_despues) == (D("9.545"), D("10.425"))
    assert len(db.execute(text("SELECT 1 FROM costeo_cambio")).all()) == 3
    # el precio nuevo es ahora el vigente
    despues = {f.producto_id: f for f in costeo.tabla_margenes(db)}
    assert despues["PROD-01"].costo == D("12.52")


def test_el_precio_no_toca_el_stock(db_sembrada):
    from cba import inventario

    costeo.registrar_precio_y_recalcular(
        db_sembrada, insumo_id="INS-01", proveedor_id="PROV-01", precio=D("56"),
        unidad_precio="Bs/kg",
    )
    assert inventario.saldo(db_sembrada, "INS-01") == D("2500")


# --- HTTP ---------------------------------------------------------------------------------


@pytest.fixture
def cliente(db_sembrada):
    return TestClient(app)


def test_get_costos_devuelve_strings_decimales(cliente):
    r = cliente.get("/costos")
    assert r.status_code == 200
    por_id = {f["producto_id"]: f for f in r.json()}
    p3 = por_id["PROD-03"]
    assert p3["precio"] == "22.00" and p3["costo"] == "9.55" and p3["margen"] == "56.6"
    assert p3["costo_exacto"] == "9.545"
    assert all(isinstance(v, str) for v in p3.values())
    assert cliente.get("/api/costos").json() == r.json()


def test_post_precios_alza_de_la_carne(cliente):
    body = {"insumo_id": "INS-01", "proveedor_id": "PROV-01", "precio": "56.00",
            "unidad_precio": "Bs/kg"}
    r = cliente.post("/precios", json=body)
    assert r.status_code == 201
    out = r.json()
    assert out["precio_unitario"] == "0.056"
    esperado = {
        "PROD-01": ("11.40", "12.52", "59.3", "55.3"),
        "PROD-02": ("15.40", "17.00", "56.0", "51.4"),
        "PROD-03": ("9.55", "10.43", "56.6", "52.6"),
    }
    got = {a["producto_id"]: (a["costo_antes"], a["costo_despues"], a["margen_antes"],
                              a["margen_despues"]) for a in out["afectados"]}
    assert got == esperado
    despues = {f["producto_id"]: f for f in cliente.get("/costos").json()}
    assert despues["PROD-03"]["costo"] == "10.43" and despues["PROD-04"]["costo"] == "3.60"


def test_post_precios_errores_con_formato_de_api(cliente):
    malo = {"insumo_id": "INS-04", "proveedor_id": "PROV-04", "precio": "5",
            "unidad_precio": "Bs/kg"}
    r = cliente.post("/precios", json=malo)
    assert r.status_code == 422
    assert r.json()["error"]["codigo"] == "unidad_incompatible"
    r = cliente.post("/precios", json={**malo, "insumo_id": "INS-99", "unidad_precio": "Bs/u"})
    assert r.status_code == 404 and r.json()["error"]["codigo"] == "insumo_no_encontrado"
    r = cliente.post("/precios", json={**malo, "precio": "-1", "unidad_precio": "Bs/u"})
    assert r.status_code == 422
