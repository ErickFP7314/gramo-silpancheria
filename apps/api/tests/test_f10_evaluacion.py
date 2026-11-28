"""F10: backtest y simulación de políticas. Sin base de datos."""
import json
from decimal import Decimal

from cba.ia.application.evaluacion import ejecutar_evaluacion
from cba.ia.domain.simulacion import simular
from cba.ia.infra.metricas import wape

D = Decimal


def test_simulacion_quiebre_y_merma():
    # Sin compras: 100 g, demanda 60 + 60 -> quiebre de 20 g el día 1
    r = simular(lambda t, p: D("0"), [D("60"), D("60")], D("100"), 1, None, [D("1")] * 2)
    assert r.quiebres == 1 and r.faltante == D("20") and r.faltante_bs == D("20")
    # Vida útil 2 días: lo que sobra el día 1 se pierde
    r2 = simular(lambda t, p: D("0"), [D("10"), D("10"), D("10")], D("100"), 1, 2, [D("2")] * 3)
    assert r2.merma == D("80") and r2.merma_bs == D("160")


def test_simulacion_pedido_llega_tras_el_plazo():
    pedidos = {0: D("50")}
    r = simular(lambda t, p: pedidos.get(t, D("0")), [D("10"), D("10"), D("10")],
                D("10"), 2, None, [D("1")] * 3)
    # dia0 consume 10 (queda 0); pedido llega dia2 -> dia1 sin stock, dia2 se sirve
    assert r.quiebres == 1 and r.costo_compras_bs == D("50")


def test_wape_exacto():
    import numpy as np

    assert wape(np.array([10.0, 10.0]), np.array([8.0, 14.0])) == D("0.3")


def test_eval_escribe_md_y_json_con_aviso_sintetico(tmp_path):
    r = ejecutar_evaluacion(carpeta_salida=tmp_path)
    md = (tmp_path / "resultados.md").read_text(encoding="utf-8")
    js = json.loads((tmp_path / "resultados.json").read_text(encoding="utf-8"))
    assert md.strip() and "SINTÉTICOS" in md and "20261128" in md
    assert js["origen_datos"] == "sintetico" and js["semilla"] == 20261128
    assert set(js["pronostico"]["h1_7"]) == {"AutoETS", "SeasonalNaive", "PromedioMovil"}
    assert set(js["compras"]["agregado"]) == {"tradicional", "promedio_movil", "ia"}
    assert "INS-01" in js["escenario_oficial"]
    assert r.datos == js


def test_eval_es_determinista(tmp_path):
    from datetime import date

    a = ejecutar_evaluacion(carpeta_salida=tmp_path / "a", fecha=date(2026, 11, 28))
    b = ejecutar_evaluacion(carpeta_salida=tmp_path / "b", fecha=date(2026, 11, 28))
    assert a.datos == b.datos
