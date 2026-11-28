"""F01: importación y validación del paquete oficial. Requiere Postgres (ver test_health)."""
import csv
import shutil
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from conftest import RAIZ_REPO
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from cba import catalogo, compras, inventario, pedidos
from cba.cli import main as cli_main
from cba.importacion import ImportacionInvalida, importar_oficial, validar_carpeta

OFICIAL = RAIZ_REPO / "data" / "oficial"


def _contar(db, tabla):
    return db.execute(text(f"SELECT count(*) FROM {tabla}")).scalar()


def test_importa_los_13_insumos_y_el_catalogo(db_sembrada):
    db = db_sembrada
    insumos = catalogo.listar_insumos(db)
    assert [i.id for i in insumos] == [f"INS-{n:02d}" for n in range(1, 14)]
    assert {i.unidad for i in insumos} <= {"g", "ml", "unid"}
    carne = catalogo.obtener_insumo(db, "INS-01")
    assert carne.stock_minimo == Decimal("1500")
    menu = catalogo.listar_menu(db)
    assert {p.id: p.area for p in menu} == {
        "PROD-01": "Cocina", "PROD-02": "Cocina", "PROD-03": "Cocina",
        "PROD-04": "Barra", "PROD-05": "Barra",
    }
    assert len(catalogo.obtener_receta(db, "PROD-01")) == 9
    assert _contar(db, "proveedor") == 8


def test_saldo_inicial_es_apertura_y_no_descuenta_historia(db_sembrada):
    db = db_sembrada
    saldos = inventario.saldos(db)
    assert saldos["INS-01"] == Decimal("2500")
    assert saldos["INS-11"] == Decimal("3500")
    assert saldos["INS-13"] == Decimal("100")
    # un solo movimiento por insumo, de tipo saldo_inicial: ni pedidos ni mermas descontaron
    tipos = db.execute(text("SELECT DISTINCT tipo FROM movimiento_inventario")).scalars().all()
    assert tipos == ["saldo_inicial"]
    assert _contar(db, "movimiento_inventario") == 13
    for insumo_id, cantidad in saldos.items():
        assert inventario.saldo_por_kardex(db, insumo_id) == cantidad
    # la historia sí está, como historia
    assert pedidos.contar_pedidos(db) == 3
    assert inventario.contar_mermas_historicas(db) == 6


def test_pedidos_del_escenario_no_se_importan(db_sembrada):
    codigos = db_sembrada.execute(text("SELECT codigo FROM pedido ORDER BY codigo")).scalars().all()
    assert codigos == ["PED-098", "PED-099", "PED-100"]
    total = db_sembrada.execute(text("SELECT total FROM pedido WHERE codigo='PED-098'")).scalar()
    assert total == Decimal("76.00")


def test_ph04_se_importa_sin_ser_precio_vigente(db_sembrada):
    db = db_sembrada
    assert compras.precio_vigente(db, "INS-01") == Decimal("0.048")
    hist = compras.historial_precios(db, "INS-01")
    historia = {p.vigente_desde.date().isoformat(): p for p in hist}
    ph04 = historia["2026-11-27"]
    assert ph04.precio_unitario == Decimal("0.056") and ph04.estado == "referencia"
    assert _contar(db, "precio_insumo") == 10 + 13


def test_precios_por_unidad_base_son_decimal_exacto(db_sembrada):
    vigentes = compras.precios_vigentes(db_sembrada)
    assert vigentes["INS-10"] == Decimal("0.016")  # Bs/ml, no Bs/L
    assert vigentes["INS-04"] == Decimal("0.9")  # Bs/unid
    assert all(isinstance(v, Decimal) for v in vigentes.values())


def test_seed_es_idempotente(db_sembrada):
    db = db_sembrada
    antes = {t: _contar(db, t) for t in
             ("insumo", "producto", "receta_linea", "precio_insumo", "pedido",
              "pedido_item", "merma", "movimiento_inventario", "inventario_saldo")}
    res = importar_oficial(db, OFICIAL)
    db.commit()
    despues = {t: _contar(db, t) for t in antes}
    assert antes == despues
    assert sum(res.creados.values()) == 0
    assert inventario.saldo(db, "INS-01") == Decimal("2500")


def test_kardex_es_append_only(db_sembrada):
    with pytest.raises(DBAPIError, match="append-only"):
        db_sembrada.execute(text("UPDATE movimiento_inventario SET cantidad = 1"))
    db_sembrada.rollback()
    with pytest.raises(DBAPIError, match="append-only"):
        db_sembrada.execute(text("DELETE FROM movimiento_inventario"))
    db_sembrada.rollback()


def test_registrar_saldo_inicial_es_publico_e_idempotente(db_sembrada):
    db = db_sembrada
    assert inventario.registrar_saldo_inicial(db, insumo_id="INS-01", cantidad="999") is False
    assert inventario.saldo(db, "INS-01") == Decimal("2500")


def _copia_con(tmp_path: Path, archivo: str, cambiar) -> Path:
    destino = tmp_path / "oficial"
    shutil.copytree(OFICIAL, destino)
    ruta = destino / archivo
    with ruta.open(newline="", encoding="utf-8") as fh:
        filas = list(csv.DictReader(fh))
        campos = list(filas[0].keys())
    cambiar(filas)
    with ruta.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)
    return destino


def test_validacion_detecta_receta_con_insumo_inexistente(tmp_path):
    def romper(filas):
        filas[0]["id_insumo"] = "INS-99"

    plan, informe = validar_carpeta(_copia_con(tmp_path, "02_recetas.csv", romper))
    assert plan is None
    assert any("02_recetas.csv:2" in e and "INS-99" in e for e in informe.errores)


def test_validacion_detecta_unidad_invalida_y_no_escribe_nada(db, tmp_path):
    def romper(filas):
        filas[0]["unidad"] = "kg"

    carpeta = _copia_con(tmp_path, "03_proveedores_insumos.csv", romper)
    with pytest.raises(ImportacionInvalida) as exc:
        importar_oficial(db, carpeta)
    assert any("unidad 'kg' inválida" in e for e in exc.value.informe.errores)
    assert _contar(db, "insumo") == 0 and _contar(db, "movimiento_inventario") == 0


def test_validacion_detecta_subtotal_incoherente(tmp_path):
    def romper(filas):
        filas[0]["subtotal_bs"] = "1.00"

    _, informe = validar_carpeta(_copia_con(tmp_path, "06_pedidos_ventas.csv", romper))
    assert any("subtotal" in e for e in informe.errores)


def test_informe_del_paquete_oficial_es_valido_y_documenta_las_trampas():
    plan, informe = validar_carpeta(OFICIAL)
    assert plan is not None and informe.ok
    texto = informe.texto()
    assert "PH-04" in texto and "PED-101" in texto and "13 insumos" in texto
    assert informe.advertencias == []  # el paquete es coherente entre sus archivos


def test_cli_seed_con_datos_invalidos_sale_con_error(tmp_path, capsys):
    carpeta = tmp_path / "vacia"
    carpeta.mkdir()
    assert cli_main(["seed", "--datos", str(carpeta)]) == 1
    assert "No existe" in capsys.readouterr().err


def test_cli_seed_solo_validar(capsys):
    assert cli_main(["seed", "--solo-validar"]) == 0
    assert "VÁLIDO" in capsys.readouterr().out


def test_precio_vigente_respeta_la_fecha(db_sembrada):
    antes_del_dia_13 = datetime(2026, 11, 8, tzinfo=UTC)
    # el costo inicial rige desde la apertura; antes de esa fecha rige la historia (0.046)
    assert compras.precio_vigente(db_sembrada, "INS-01", antes_del_dia_13) == Decimal("0.046")
