"""Engine y sesiones de SQLAlchemy compartidos."""
from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session

from cba.shared.config import get_settings


class Base(DeclarativeBase):
    """Base declarativa común: Alembic ve todas las tablas desde un solo metadata."""


@lru_cache
def get_engine() -> Engine:
    return create_engine(get_settings().database_url, pool_pre_ping=True)


def get_session() -> Iterator[Session]:
    """Dependencia de FastAPI: una transacción por petición (commit al final, rollback si falla)."""
    with Session(get_engine()) as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
