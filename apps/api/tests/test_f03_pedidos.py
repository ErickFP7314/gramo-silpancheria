"""F03 (lado API): menú, POST /pedidos con Idempotency-Key, totales, validación y listados."""
import threading
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from cba.main import app

PED_101 = {"modalidad": "mesa", "mesa": 3, "items": [
    {"producto_id": "PROD-01", "cantidad": 6}, {"producto_id": "PROD-04", "cantidad": 4}]}
PED_102 = {"modalidad": "llevar", "items": [
    {"producto_id": "PROD-01", "cantidad": 4}, {"producto_id": "PROD-03", "cantidad": 4},
    {"producto_id": "PROD-05", "cantidad": 2}]}


@pytest.fixture
def cliente(db_sembrada):
    return TestClient(app)


def _post(cliente, cuerpo, clave="clave-1", prefijo="/api"):
    return cliente.post(f"{prefijo}/pedidos", json=cuerpo, headers={"Idempotency-Key": clave})


def _contar(db, tabla: str) -> int:
    n = db.execute(text(f"SELECT COUNT(*) FROM {tabla}")).scalar()
    db.rollback()
    return n


def test_menu_con_ids_oficiales_precio_string_y_area_en_minusculas(cliente):
    for prefijo in ("", "/api"):
        menu = cliente.get(f"{prefijo}/menu").json()
        assert [p["id"] for p in menu] == ["PROD-01", "PROD-02", "PROD-03", "PROD-04", "PROD-05"]
        assert menu[0] == {"id": "PROD-01", "nombre": "Silpancho Clásico Cochabambino",
                           "precio": "28.00", "area": "cocina", "categoria": "Platos"}
        assert {p["area"] for p in menu} == {"cocina", "barra"}


def test_crear_pedido_devuelve_201_con_total_y_lineas(cliente):
    r = _post(cliente, PED_101)
    assert r.status_code == 201
    p = r.json()
    assert p["id"] == 101 and p["codigo"] == "PED-101"  # sigue a la historia PED-098..100
    assert p["modalidad"] == "mesa" and p["mesa"] == 3
    assert p["total"] == "208.00" and p["envases"] == 0 and p["estado"] == "pendiente"
    assert p["creado_en"].endswith("-04:00")
    assert p["items"] == [
        {"producto_id": "PROD-01", "nombre": "Silpancho Clásico Cochabambino", "cantidad": 6,
         "precio_unitario": "28.00", "subtotal": "168.00"},
        {"producto_id": "PROD-04", "nombre": "Jugo de Naranja Natural (400 ml)", "cantidad": 4,
         "precio_unitario": "10.00", "subtotal": "40.00"},
    ]


def test_para_llevar_sin_mesa_y_con_envases(cliente):
    p = _post(cliente, PED_102 | {"mesa": 7}).json()
    assert (p["modalidad"], p["mesa"], p["total"], p["envases"]) == ("llevar", None, "216.00", 8)
    # alias del dominio también aceptado
    q = _post(cliente, PED_102 | {"modalidad": "para_llevar"}, clave="otra").json()
    assert q["modalidad"] == "llevar" and q["envases"] == 8


def test_misma_clave_devuelve_el_mismo_pedido_sin_descontar_dos_veces(cliente, db_sembrada):
    primero = _post(cliente, PED_101)
    movs = _contar(db_sembrada, "movimiento_inventario")
    comandas = _contar(db_sembrada, "comanda")
    saldos = cliente.get("/api/inventario/saldos").json()
    segundo = _post(cliente, PED_101)
    assert (primero.status_code, segundo.status_code) == (201, 200)
    assert segundo.json() == primero.json()
    assert _contar(db_sembrada, "pedido") == 4  # 3 históricos + 1
    assert _contar(db_sembrada, "movimiento_inventario") == movs
    assert _contar(db_sembrada, "comanda") == comandas
    assert cliente.get("/api/inventario/saldos").json() == saldos


def test_misma_clave_en_paralelo_crea_un_solo_pedido(db_sembrada):
    barrera = threading.Barrier(5)

    def enviar(_):
        c = TestClient(app)
        barrera.wait()
        return _post(c, PED_101, clave="carrera")

    with ThreadPoolExecutor(max_workers=5) as ex:
        respuestas = list(ex.map(enviar, range(5)))
    assert sorted(r.status_code for r in respuestas) == [200, 200, 200, 200, 201]
    assert {r.json()["id"] for r in respuestas} == {101}
    assert _contar(db_sembrada, "pedido WHERE idempotency_key = 'carrera'") == 1
    saldo = db_sembrada.execute(text(
        "SELECT cantidad FROM inventario_saldo WHERE insumo_id = 'INS-01'")).scalar()
    assert saldo == Decimal(2500 - 6 * 140)  # un solo descuento


def test_sin_idempotency_key_responde_400(cliente):
    r = cliente.post("/api/pedidos", json=PED_101)
    assert r.status_code == 400
    assert r.json()["error"]["codigo"] == "falta_clave"


@pytest.mark.parametrize(("cuerpo", "codigo"), [
    ({"modalidad": "delivery", "items": [{"producto_id": "PROD-01", "cantidad": 1}]},
     "modalidad_invalida"),
    ({"modalidad": "mesa", "items": [{"producto_id": "PROD-01", "cantidad": 1}]},
     "mesa_requerida"),
    ({"modalidad": "mesa", "mesa": 2, "items": []}, "pedido_vacio"),
    ({"modalidad": "mesa", "mesa": 2, "items": [{"producto_id": "PROD-99", "cantidad": 1}]},
     "producto_no_encontrado"),
    ({"modalidad": "mesa", "mesa": 2, "items": [{"producto_id": "PROD-01", "cantidad": 0}]},
     "cantidad_invalida"),
    ({"modalidad": "mesa", "mesa": 2}, "validacion"),
    ({"modalidad": "mesa", "mesa": 2, "items": [{"producto_id": "PROD-01", "cantidad": "x"}]},
     "validacion"),
])
def test_pedido_invalido_responde_422_con_formato_de_error(cliente, db_sembrada, cuerpo, codigo):
    r = _post(cliente, cuerpo, clave=f"inv-{codigo}")
    assert r.status_code == 422
    err = r.json()["error"]
    assert err["codigo"] == codigo and err["mensaje"] and "detalle" in err
    assert _contar(db_sembrada, "pedido") == 3  # nada se escribió


def test_un_pedido_invalido_no_gasta_numero(cliente):
    _post(cliente, {"modalidad": "mesa", "mesa": 1, "items": []}, clave="vacio")
    assert _post(cliente, PED_101).json()["id"] == 101


def test_lineas_repetidas_se_suman(cliente):
    cuerpo = {"modalidad": "mesa", "mesa": 1, "items": [
        {"producto_id": "PROD-04", "cantidad": 1}, {"producto_id": "PROD-04", "cantidad": 2}]}
    p = _post(cliente, cuerpo).json()
    assert p["items"][0]["cantidad"] == 3 and p["total"] == "30.00"


def test_listar_pedidos_mas_nuevo_primero_y_obtener_uno(cliente):
    _post(cliente, PED_101, clave="a")
    _post(cliente, PED_102, clave="b")
    lista = cliente.get("/api/pedidos?limite=3").json()
    assert [p["id"] for p in lista] == [102, 101, 100]
    assert lista[2]["estado"] == "entregado"  # PED-100 es historia
    assert cliente.get("/pedidos/102").json()["total"] == "216.00"
    r = cliente.get("/api/pedidos/555")
    assert r.status_code == 404 and r.json()["error"]["codigo"] == "pedido_no_encontrado"


def test_cancelar_por_http_devuelve_el_pedido_cancelado(cliente):
    _post(cliente, PED_101)
    r = cliente.post("/api/pedidos/101/cancelar")
    assert r.status_code == 200 and r.json()["estado"] == "cancelado"
    saldos = {s["insumo_id"]: s["cantidad"] for s in cliente.get("/api/inventario/saldos").json()}
    assert saldos["INS-01"] == "2500" and saldos["INS-11"] == "3500"


def test_cors_permite_la_web_con_credenciales(cliente):
    r = cliente.options("/api/pedidos", headers={
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type,idempotency-key",
    })
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert r.headers["access-control-allow-credentials"] == "true"
    otro = cliente.options("/api/pedidos", headers={
        "Origin": "http://evil.example", "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in otro.headers


def test_health_tambien_bajo_api(cliente):
    assert cliente.get("/api/health").json() == {"status": "ok", "db": "ok"}
