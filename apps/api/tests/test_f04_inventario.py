"""F04: descuento automático de inventario, envases, alertas de stock mínimo y reverso.

Dominio sin base; casos de uso y endpoints con Postgres real (base cba_test).
"""
import random
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from ayuda_pedidos import PEDIDOS, cuerpo_api, postear_en_paralelo, sembrar_desde_cero
from fastapi.testclient import TestClient
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from cba import inventario, pedidos
from cba.alertas.domain.regla import Accion, decidir
from cba.main import app
from cba.pedidos.domain.calculo import consumo, envases, normalizar_modalidad, total
from cba.shared.db import get_engine

D = Decimal
INICIAL = {
    "INS-01": D(2500), "INS-02": D(5000), "INS-03": D(6000), "INS-04": D(60), "INS-05": D(2000),
    "INS-06": D(30), "INS-07": D(2500), "INS-08": D(2000), "INS-09": D(600), "INS-10": D(4000),
    "INS-11": D(3500), "INS-12": D(48), "INS-13": D(100),
}


# --- dominio puro -----------------------------------------------------------------------


def test_envase_uno_por_plato_para_llevar_y_ninguno_para_bebidas():
    cat = {"PROD-01": "Platos", "PROD-03": "Platos", "PROD-05": "Bebidas"}
    items = {"PROD-01": 4, "PROD-03": 4, "PROD-05": 2}  # PED-102
    assert envases(items, cat, para_llevar=True) == 8
    assert envases(items, cat, para_llevar=False) == 0
    assert envases({"PROD-05": 5}, cat, para_llevar=True) == 0


def test_consumo_explota_recetas_en_unidades_base():
    recetas = {"PROD-01": [("INS-01", D("140")), ("INS-04", D("1"))],
               "PROD-04": [("INS-11", D("500"))]}
    out = consumo({"PROD-01": 6, "PROD-04": 4}, recetas, n_envases=2, envase_id="INS-13")
    assert out == {"INS-01": D("840"), "INS-04": D("6"), "INS-11": D("2000"), "INS-13": D("2")}


def test_total_exacto_y_modalidades():
    assert total({"PROD-01": 6, "PROD-04": 4}, {"PROD-01": D("28.00"), "PROD-04": D("10.00")}) \
        == D("208.00")
    assert normalizar_modalidad("llevar") == normalizar_modalidad("Para llevar") == "para_llevar"
    assert normalizar_modalidad("Mesa") == "mesa"
    assert normalizar_modalidad("delivery") is None


def test_regla_de_alerta_abre_una_sola_vez_y_cierra_al_reponer():
    assert decidir(D(440), D(1500), hay_abierta=False) is Accion.ABRIR
    assert decidir(D(300), D(1500), hay_abierta=True, valor_abierta=D(440)) is Accion.ACTUALIZAR
    assert decidir(D(440), D(1500), hay_abierta=True, valor_abierta=D(440)) is Accion.NADA
    assert decidir(D(1500), D(1500), hay_abierta=True) is Accion.CERRAR  # >= mínimo cierra
    assert decidir(D(1500), D(1500), hay_abierta=False) is Accion.NADA


# --- casos de uso con base -----------------------------------------------------------------


def _crear(db, items, modalidad="mesa", mesa=1, clave=None):
    vista, creado = pedidos.crear_pedido(
        db, idempotency_key=clave or str(uuid.uuid4()), modalidad=modalidad, mesa=mesa,
        items=list(items.items()),
    )
    db.commit()
    return vista, creado


def _saldos(db) -> dict[str, Decimal]:
    db.expire_all()
    out = inventario.saldos(db)
    db.rollback()  # no dejar una transacción abierta: bloquearía el TRUNCATE de la siembra
    return out


def _alertas_abiertas(db) -> dict[str, Decimal]:
    from cba import alertas

    db.expire_all()
    out = {a.insumo_id: a.valor for a in alertas.listar_alertas(db, abiertas=True)}
    db.rollback()
    return out


def test_pedido_descuenta_cada_insumo_de_la_receta(db_sembrada):
    _crear(db_sembrada, {"PROD-01": 1})
    s = _saldos(db_sembrada)
    receta = {"INS-01": 140, "INS-02": 120, "INS-03": 180, "INS-04": 1, "INS-05": 30,
              "INS-07": 50, "INS-08": 30, "INS-09": 10, "INS-10": 35}
    for insumo_id, inicial in INICIAL.items():
        assert s[insumo_id] == inicial - receta.get(insumo_id, 0), insumo_id


def test_para_llevar_descuenta_envases_solo_por_plato(db_sembrada):
    vista, _ = _crear(db_sembrada, {"PROD-03": 3, "PROD-04": 2, "PROD-05": 1}, "llevar", None)
    assert vista.envases == 3
    assert _saldos(db_sembrada)["INS-13"] == D(97)
    movs = [m for m in inventario.listar_movimientos(db_sembrada, "INS-13")
            if m.tipo == "consumo_venta"]
    assert [m.cantidad for m in movs] == [D(-3)]


def test_kardex_append_only_y_saldo_igual_a_suma_de_movimientos(db_sembrada):
    _crear(db_sembrada, {"PROD-01": 2, "PROD-04": 1})
    _crear(db_sembrada, {"PROD-02": 1}, "llevar", None)
    for insumo_id in INICIAL:
        assert inventario.saldo(db_sembrada, insumo_id) == inventario.saldo_por_kardex(
            db_sembrada, insumo_id
        )
    with pytest.raises(DBAPIError, match="append-only"):
        db_sembrada.execute(text("UPDATE movimiento_inventario SET cantidad = 0"))
    db_sembrada.rollback()


def test_consumo_guarda_referencia_y_costo_de_reposicion(db_sembrada):
    vista, _ = _crear(db_sembrada, {"PROD-04": 1})
    mov = [m for m in inventario.kardex(db_sembrada, "INS-11") if m.tipo == "consumo_venta"][0]
    assert (mov.referencia_tipo, mov.referencia_id) == ("pedido", vista.codigo)
    assert mov.costo_unitario == D("0.0072") and mov.cantidad == D(-500)
    assert mov.saldo == D(3000)


def test_stock_negativo_se_permite_y_queda_alertado(db_sembrada):
    vista, creado = _crear(db_sembrada, {"PROD-04": 10})  # 5000 g de naranja, hay 3500
    assert creado
    assert _saldos(db_sembrada)["INS-11"] == D(-1500)
    assert _alertas_abiertas(db_sembrada) == {"INS-11": D(-1500)}


def test_una_sola_alerta_abierta_por_insumo_y_se_actualiza(db_sembrada):
    _crear(db_sembrada, {"PROD-04": 4})  # 3500 -> 1500 (< 2000): abre
    _crear(db_sembrada, {"PROD-04": 1})  # 1500 -> 1000: sigue abierta, se actualiza
    _crear(db_sembrada, {"PROD-04": 1})  # 1000 -> 500
    assert _alertas_abiertas(db_sembrada) == {"INS-11": D(500)}
    n = db_sembrada.scalar(text("SELECT COUNT(*) FROM alerta WHERE insumo_id = 'INS-11'"))
    assert n == 1


def test_cancelar_crea_reverso_devuelve_stock_y_cierra_la_alerta(db_sembrada):
    vista, _ = _crear(db_sembrada, {"PROD-04": 4, "PROD-01": 1})
    assert "INS-11" in _alertas_abiertas(db_sembrada)
    movimientos_antes = len(inventario.kardex(db_sembrada))
    cancelado = pedidos.cancelar_pedido(db_sembrada, vista.id)
    db_sembrada.commit()
    assert cancelado.estado == "cancelado"
    assert _saldos(db_sembrada) == INICIAL
    assert _alertas_abiertas(db_sembrada) == {}
    kardex = inventario.kardex(db_sembrada)
    reversos = [m for m in kardex if m.tipo == "reverso_venta"]
    assert len(kardex) == movimientos_antes + len(reversos)  # nada se borró
    assert {m.referencia_id for m in reversos} == {vista.codigo}
    # cancelar dos veces no revierte dos veces
    pedidos.cancelar_pedido(db_sembrada, vista.id)
    db_sembrada.commit()
    assert len(inventario.kardex(db_sembrada)) == len(kardex)
    assert _saldos(db_sembrada) == INICIAL


def test_cancelar_mantiene_abierta_la_alerta_si_sigue_bajo_minimo(db_sembrada):
    _crear(db_sembrada, {"PROD-04": 4})  # 1500: abierta
    segundo, _ = _crear(db_sembrada, {"PROD-04": 1})  # 1000
    pedidos.cancelar_pedido(db_sembrada, segundo.id)
    db_sembrada.commit()
    assert _alertas_abiertas(db_sembrada) == {"INS-11": D(1500)}


def test_pedido_historico_no_se_cancela(db_sembrada):
    cliente = TestClient(app)
    r = cliente.post("/api/pedidos/98/cancelar")
    assert r.status_code == 409
    assert r.json()["error"]["codigo"] == "pedido_no_cancelable"
    assert cliente.post("/api/pedidos/999/cancelar").status_code == 404


def test_endpoints_de_saldos_kardex_y_alertas(db_sembrada):
    cliente = TestClient(app)
    cliente.post("/api/pedidos", json={"modalidad": "llevar",
                                       "items": [{"producto_id": "PROD-04", "cantidad": 4},
                                                 {"producto_id": "PROD-03", "cantidad": 1}]},
                 headers={"Idempotency-Key": "f04-endpoints"})
    saldos = {s["insumo_id"]: s for s in cliente.get("/api/inventario/saldos").json()}
    assert saldos["INS-11"] == saldos["INS-11"] | {
        "insumo_id": "INS-11", "nombre": "Naranja fresca para jugo", "unidad": "g",
        "cantidad": "1500", "minimo": "2000", "bajo_minimo": True}
    assert saldos["INS-01"]["bajo_minimo"] is False and len(saldos) == 13

    k = cliente.get("/api/inventario/kardex", params={"insumo": "INS-11"}).json()
    assert [(m["tipo"], m["cantidad"], m["saldo"], m["referencia"]) for m in k] == [
        ("venta", "-2000", "1500", "PED-101"),  # más nuevo primero
        ("saldo_inicial", "3500", "3500", None)]
    assert k[0]["creado_en"].endswith("-04:00") and k[0]["tipo_kardex"] == "consumo_venta"
    envase = cliente.get("/api/inventario/kardex", params={"insumo": "INS-13"}).json()[0]
    assert (envase["tipo"], envase["cantidad"], envase["saldo"]) == ("envase", "-1", "99")

    cliente.post("/api/pedidos/101/cancelar")
    k = cliente.get("/api/inventario/kardex", params={"insumo": "INS-11"}).json()
    assert [(m["tipo"], m["cantidad"], m["saldo"]) for m in k][0] == ("venta", "2000", "3500")
    assert k[0]["tipo_kardex"] == "reverso_venta"

    pagina = cliente.get("/api/inventario/kardex", params={"limite": 5}).json()
    resto = cliente.get("/api/inventario/kardex",
                        params={"limite": 500, "antes_de": pagina[-1]["id"]}).json()
    ids = [m["id"] for m in pagina + resto]
    assert ids == sorted(ids, reverse=True) and len(set(ids)) == len(ids)
    assert cliente.get("/api/inventario/kardex?insumo=INS-99").status_code == 404


def test_endpoint_de_alertas(db_sembrada):
    cliente = TestClient(app)
    cliente.post("/api/pedidos", json={"modalidad": "mesa", "mesa": 2,
                                       "items": [{"producto_id": "PROD-04", "cantidad": 4}]},
                 headers={"Idempotency-Key": "f04-alertas"})
    abiertas = cliente.get("/api/alertas", params={"abiertas": "true"}).json()
    assert len(abiertas) == 1
    a = abiertas[0]
    assert a == a | {"insumo_id": "INS-11", "nombre": "Naranja fresca para jugo",
                     "unidad": "g", "cantidad": "1500", "minimo": "2000", "abierta": True,
                     "tipo": "stock_minimo"}
    assert a["creada_en"].endswith("-04:00") and isinstance(a["id"], int)
    assert cliente.get("/api/alertas", params={"abiertas": "false"}).json() == []
    cliente.post("/api/pedidos/101/cancelar")
    assert cliente.get("/api/alertas?abiertas=true").json() == []
    cerrada = cliente.get("/api/alertas?abiertas=false").json()[0]
    assert cerrada["abierta"] is False and cerrada["cerrada_en"] and cerrada["cantidad"] == "3500"


# --- propiedad: el saldo siempre cuadra y cancelar todo vuelve al inicio -----------------

_PEDIDO = st.fixed_dictionaries({
    "items": st.dictionaries(
        st.sampled_from(["PROD-01", "PROD-02", "PROD-03", "PROD-04", "PROD-05"]),
        st.integers(1, 6), min_size=1, max_size=5,
    ),
    "llevar": st.booleans(),
})


@settings(max_examples=12, deadline=None,
          suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(lote=st.lists(_PEDIDO, min_size=1, max_size=5))
def test_propiedad_saldo_cuadra_y_cancelar_todo_devuelve_el_inicial(db_sembrada, lote):
    creados = []
    for p in lote:
        vista, _ = _crear(db_sembrada, p["items"], "llevar" if p["llevar"] else "mesa",
                          None if p["llevar"] else 4)
        creados.append(vista.id)
        for insumo_id in INICIAL:
            assert inventario.saldo(db_sembrada, insumo_id) == inventario.saldo_por_kardex(
                db_sembrada, insumo_id)
    for pedido_id in creados:
        pedidos.cancelar_pedido(db_sembrada, pedido_id)
        db_sembrada.commit()
    assert _saldos(db_sembrada) == INICIAL
    assert _alertas_abiertas(db_sembrada) == {}


# --- concurrencia ----------------------------------------------------------------------------


def _lote_aleatorio(semilla: int, n: int) -> list[tuple[str, dict]]:
    rnd = random.Random(semilla)
    lote = []
    for i in range(n):
        items = {p: rnd.randint(1, 3) for p in rnd.sample(
            ["PROD-01", "PROD-02", "PROD-03", "PROD-04", "PROD-05"], rnd.randint(1, 4))}
        llevar = rnd.random() < 0.5
        cuerpo = {"modalidad": "llevar" if llevar else "mesa",
                  "items": [{"producto_id": p, "cantidad": c} for p, c in items.items()]}
        if not llevar:
            cuerpo["mesa"] = rnd.randint(1, 9)
        lote.append((f"lote-{semilla}-{i}", cuerpo))
    return lote


def _estado_final(db) -> tuple[dict, dict]:
    return _saldos(db), _alertas_abiertas(db)


def test_n_pedidos_en_paralelo_dan_lo_mismo_que_en_serie(db):
    lote = _lote_aleatorio(semilla=2026, n=16)
    sembrar_desde_cero()
    cliente = TestClient(app)
    for clave, cuerpo in lote:
        assert cliente.post("/api/pedidos", json=cuerpo,
                            headers={"Idempotency-Key": clave}).status_code == 201
    en_serie = _estado_final(db)

    sembrar_desde_cero()
    respuestas = postear_en_paralelo(lote)
    assert all(r.status_code == 201 for r in respuestas.values())
    assert _estado_final(db) == en_serie
    assert sorted(r.json()["id"] for r in respuestas.values()) == list(range(101, 117))
    for insumo_id in INICIAL:
        assert inventario.saldo(db, insumo_id) == inventario.saldo_por_kardex(db, insumo_id)


def test_tres_pedidos_esperan_el_mismo_candado_y_cuadran(db_sembrada):
    """Prueba de que el bloqueo es real: otra transacción retiene el saldo de la carne, los
    tres pedidos del caso quedan esperando A LA VEZ en ese candado y, al soltarlo, entran
    uno tras otro sin perder ni un gramo."""
    engine = get_engine()
    bloqueo = engine.connect()
    tx = bloqueo.begin()
    bloqueo.execute(text(
        "SELECT cantidad FROM inventario_saldo WHERE insumo_id = 'INS-01' FOR UPDATE"))

    def enviar(p):
        return TestClient(app).post("/api/pedidos", json=cuerpo_api(p),
                                    headers={"Idempotency-Key": f"candado-{p['id']}"})

    with ThreadPoolExecutor(max_workers=3) as ex:
        futuros = [ex.submit(enviar, p) for p in PEDIDOS]
        esperando = 0
        limite = time.monotonic() + 10
        while time.monotonic() < limite:
            with Session(engine) as s:
                esperando = s.scalar(text(
                    "SELECT COUNT(*) FROM pg_stat_activity WHERE datname = current_database() "
                    "AND wait_event_type = 'Lock' AND query ILIKE '%FOR UPDATE%'"))
            if esperando == 3:
                break
            time.sleep(0.05)
        tx.commit()
        bloqueo.close()
        respuestas = [f.result(timeout=20) for f in futuros]
    assert esperando == 3, "los tres pedidos debían esperar el candado al mismo tiempo"
    assert all(r.status_code == 201 for r in respuestas)
    s = _saldos(db_sembrada)
    assert s["INS-01"] == D(440) and s["INS-11"] == D(500) and s["INS-13"] == D(92)


def test_el_mismo_lote_en_paralelo_tres_veces_da_lo_mismo(db):
    lote = _lote_aleatorio(semilla=7, n=10)
    resultados = []
    for _ in range(3):
        sembrar_desde_cero()
        r = postear_en_paralelo(lote)
        assert all(x.status_code == 201 for x in r.values())
        resultados.append(_estado_final(db))
    assert resultados[0] == resultados[1] == resultados[2]


def test_hilos_sin_http_tambien_cuadran(db):
    """Mismo invariante llamando al caso de uso con una sesión por hilo."""
    sembrar_desde_cero()
    barrera = threading.Barrier(6)

    def vender(i):
        with Session(get_engine()) as s:
            barrera.wait()
            pedidos.crear_pedido(s, idempotency_key=f"hilo-{i}", modalidad="mesa", mesa=1,
                                 items=[("PROD-01", 1), ("PROD-04", 1)])
            s.commit()

    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(vender, range(6)))
    s = _saldos(db)
    assert s["INS-01"] == D(2500 - 6 * 140) and s["INS-11"] == D(3500 - 6 * 500)
