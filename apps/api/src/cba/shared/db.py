"""Engine de SQLAlchemy compartido."""
from functools import lru_cache

from sqlalchemy import Engine, create_engine

from cba.shared.config import get_settings


@lru_cache
def get_engine() -> Engine:
    return create_engine(get_settings().database_url, pool_pre_ping=True)
