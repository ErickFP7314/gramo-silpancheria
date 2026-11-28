"""Configuración desde variables de entorno, con valores seguros para desarrollo local.

Las credenciales por defecto son las del contenedor de infra/docker-compose.yml
(solo desarrollo). El código no lee archivos .env: exporta las variables en el shell.
"""
from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")

    database_url: str = "postgresql+psycopg://cba:cba_local@127.0.0.1:5432/cba"
    log_level: str = "INFO"
    # Orígenes web con permiso CORS (con credenciales), separados por coma.
    cors_origins: str = "http://localhost:5173,http://localhost:4173"
    # Insumo que se descuenta 1 vez por plato en pedidos para llevar.
    envase_insumo_id: str = "INS-13"
    # SSE: latido (los proxies cortan conexiones mudas) y cada cuánto se lee el outbox.
    sse_heartbeat_s: float = 15
    sse_poll_s: float = 0.5
    sse_retry_ms: int = 2000

    # LLM (F09): workers_ai -> ollama -> plantilla | ollama -> plantilla | plantilla
    llm_provider: str = "workers_ai"
    llm_timeout_s: float = 12.0
    cf_account_id: str = ""
    cf_api_token: SecretStr = SecretStr("")
    ollama_model: str = "qwen3.5:4b"
    ollama_url: str = "http://localhost:11434"

    def origenes_cors(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
