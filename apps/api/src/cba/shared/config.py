"""Configuración desde variables de entorno, con valores seguros para desarrollo local.

Las credenciales por defecto son las del contenedor de infra/docker-compose.yml
(solo desarrollo). El código no lee archivos .env: exporta las variables en el shell.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    database_url: str = "postgresql+psycopg://cba:cba_local@127.0.0.1:5432/cba"
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
