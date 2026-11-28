"""F07: historia sintética (reproducible, etiquetada) y regla tradicional. Sin base de datos."""
import csv
from datetime import date
from decimal import Decimal

import pytest

from cba.ia.domain import supuestos as S
from cba.ia.domain.regla import regla_compra_tradicional, regla_precio_tradicional
from cba.ia.infra.generador import (
    ARCHIVOS,
    carpeta_sintetico,
    dias_historia,
    escribir_historia,
    generar_desde_oficial,
    generar_historia,
    leer_ventas,
)

D = Decimal


def test_misma_semilla_misma_historia():
    a = generar_historia(S.SEMILLA)
    b = generar_historia(S.SEMILLA)
    assert a.ventas == b.ventas
    assert generar_historia(S.SEMILLA + 1).ventas != a.ventas


def test_12_semanas_5_productos_y_enteros_no_negativos():
    h = generar_historia()
    dias = dias_historia()
    assert len(dias) == 84 and dias[-1] == date(2026, 11, 27)
    assert len(h.ventas) == 84 * 5
    assert all(isinstance(r["cantidad"], int) and r["cantidad"] >= 0 for r in h.ventas)


def test_todo_esta_etiquetado_como_sintetico():
    h = generar_desde_oficial()
    filas = h.ventas + h.mermas + h.precios
    assert filas and all(r["origen"] == "sintetico" for r in filas)


def test_patron_semanal_fin_de_semana_mas_fuerte():
    h = generar_historia()
    def media(dias_sem):
        v = [r["cantidad"] for r in h.ventas
             if r["id_producto"] == "PROD-01"
             and date.fromisoformat(r["fecha"]).weekday() in dias_sem]
        return sum(v) / len(v)
    assert media({5, 6}) > 1.5 * media({0, 1, 2})


def test_feriado_marcado():
    h = generar_historia()
    marcados = {r["fecha"] for r in h.ventas if r["es_feriado"] == 1}
    assert "2026-11-02" in marcados  # Día de Todos los Difuntos
    assert "2026-09-14" in marcados  # Cochabamba


def test_csv_escrito_lleva_origen_y_coincide_con_el_generador(tmp_path):
    h = generar_desde_oficial()
    escribir_historia(h, tmp_path)
    with (tmp_path / ARCHIVOS["ventas"]).open(encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    assert len(filas) == len(h.ventas)
    assert {r["origen"] for r in filas} == {"sintetico"}


def test_csv_versionado_es_reproducible_con_la_semilla():
    """data/sintetico/ventas_sinteticas.csv es exactamente lo que genera la semilla fija."""
    esperado = [
        (r["fecha"], r["id_producto"], str(r["cantidad"]))
        for r in generar_desde_oficial().ventas
    ]
    real = [(r["fecha"], r["id_producto"], r["cantidad"]) for r in leer_ventas(carpeta_sintetico())]
    assert real == esperado


def test_leer_ventas_rechaza_filas_sin_etiqueta(tmp_path):
    (tmp_path / ARCHIVOS["ventas"]).write_text(
        "fecha,id_producto,cantidad,es_feriado,origen\n2026-11-01,PROD-01,3,0,real\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="sintetico"):
        leer_ventas(tmp_path)


# --- regla tradicional ------------------------------------------------------------------


def test_regla_carne_440_g_repone_hasta_2x_el_minimo():
    # minimo 1500 g -> objetivo 3000 g; hay 440 -> compra 2560 g
    assert regla_compra_tradicional(D("440"), D("1500")) == D("2560")


def test_regla_naranja_500_g():
    assert regla_compra_tradicional(D("500"), D("2000")) == D("3500")


def test_regla_no_compra_si_el_stock_no_cae_bajo_el_minimo():
    assert regla_compra_tradicional(D("1500"), D("1500")) == D("0")
    assert regla_compra_tradicional(D("2500"), D("1500")) == D("0")


def test_regla_precio_se_mantiene_hasta_la_revision_mensual():
    assert regla_precio_tradicional(D("28.00")) == D("28.00")
