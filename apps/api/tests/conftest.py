"""Fixtures compartidas. Las pruebas con base usan SIEMPRE la base `cba_test` (nunca `cba`).

Se crea sola en el mismo servidor de DATABASE_URL y se migra con Alembic (así la migración
también queda probada). Cada prueba que pide `db` parte de tablas vacías.
"""
import os
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

_BASE = "postgresql+psycopg://cba:cba_local@127.0.0.1:5432/cba"
_url_servidor = make_url(os.environ.get("DATABASE_URL", _BASE))
_URL_TEST = _url_servidor.set(database="cba_test")
# Debe fijarse antes de importar cba.* (la configuración y el engine se cachean).
os.environ["DATABASE_URL"] = _URL_TEST.render_as_string(hide_password=False)

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from cba.shared.db import get_engine  # noqa: E402

RAIZ_API = Path(__file__).resolve().parents[1]
RAIZ_REPO = RAIZ_API.parents[1]
TABLAS = (
    "evento_outbox, alerta, comanda_item, comanda, "
    "costeo_cambio, receta_linea, pedido_item, pedido, merma, movimiento_inventario, "
    "inventario_saldo, precio_insumo, insumo, producto, proveedor"
)


def _crear_base_si_falta() -> None:
    admin = create_engine(_url_servidor, isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        existe = conn.execute(
            text("SELECT 1 FROM pg_database WHERE datname = 'cba_test'")
        ).scalar()
        if not existe:
            conn.execute(text("CREATE DATABASE cba_test"))
    admin.dispose()


@pytest.fixture(scope="session")
def esquema():
    _crear_base_si_falta()
    cfg = Config(str(RAIZ_API / "alembic.ini"))
    cfg.set_main_option("script_location", str(RAIZ_API / "migrations"))
    command.upgrade(cfg, "head")
    return get_engine()


@pytest.fixture
def db(esquema):
    """Sesión sobre tablas vacías (TRUNCATE antes de cada prueba)."""
    with esquema.begin() as conn:
        conn.execute(text(f"TRUNCATE {TABLAS} RESTART IDENTITY CASCADE"))
    with Session(esquema) as session:
        yield session
        session.rollback()


@pytest.fixture
def db_sembrada(db):
    """Base con el paquete oficial importado (como `make seed`)."""
    from cba.importacion import importar_oficial

    importar_oficial(db, RAIZ_REPO / "data" / "oficial")
    db.commit()
    return db
