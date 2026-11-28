"""Adaptadores de LLM (F09). Las credenciales vienen solo de variables de entorno.

Nunca se registran tokens ni cuerpos de petición en los logs.
"""
import logging
from collections.abc import Callable

import httpx

from cba.ia.domain.llm import LlmClient, LlmError, Solicitud
from cba.ia.domain.plantilla import explicacion_plantilla
from cba.shared.config import Settings

logger = logging.getLogger(__name__)

MODELO_WORKERS = "@cf/zai-org/glm-4.7-flash"
MAX_TOKENS = 900


class WorkersAiLlm:
    nombre = "workers_ai"
    fuente = "llm"

    def __init__(
        self, account_id: str, token: str, timeout_s: float = 12.0,
        transport: httpx.BaseTransport | None = None,
    ):
        self._account = account_id
        self._token = token
        self._timeout = timeout_s
        self._transport = transport

    @property
    def url(self) -> str:
        return (
            f"https://api.cloudflare.com/client/v4/accounts/{self._account}/ai/run/{MODELO_WORKERS}"
        )

    def cuerpo(self, s: Solicitud) -> dict:
        # Sin enable_thinking=false, GLM-4.7-Flash gasta los tokens razonando y content llega null.
        return {
            "messages": s.messages,
            "max_tokens": MAX_TOKENS,
            "chat_template_kwargs": {"enable_thinking": False},
        }

    def generar(self, solicitud: Solicitud) -> str:
        if not self._account or not self._token:
            raise LlmError("Workers AI sin credenciales (CF_ACCOUNT_ID / CF_API_TOKEN)")
        try:
            with httpx.Client(timeout=self._timeout, transport=self._transport) as c:
                r = c.post(
                    self.url, json=self.cuerpo(solicitud),
                    headers={"Authorization": f"Bearer {self._token}"},
                )
            r.raise_for_status()
            contenido = r.json()["result"]["choices"][0]["message"]["content"]
        except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
            raise LlmError(f"Workers AI falló: {type(exc).__name__}") from exc
        if not contenido:
            raise LlmError("Workers AI devolvió content vacío")
        return contenido


class OllamaLlm:
    nombre = "ollama"
    fuente = "local"

    def __init__(
        self, url: str = "http://localhost:11434", modelo: str = "qwen3.5:4b",
        timeout_s: float = 12.0, transport: httpx.BaseTransport | None = None,
    ):
        self._url = url.rstrip("/")
        self._modelo = modelo
        self._timeout = timeout_s
        self._transport = transport

    def cuerpo(self, s: Solicitud) -> dict:
        return {
            "model": self._modelo, "messages": s.messages, "stream": False,
            "think": False, "format": "json",
        }

    def generar(self, solicitud: Solicitud) -> str:
        try:
            with httpx.Client(timeout=self._timeout, transport=self._transport) as c:
                r = c.post(f"{self._url}/api/chat", json=self.cuerpo(solicitud))
            r.raise_for_status()
            contenido = r.json()["message"]["content"]
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
            raise LlmError(f"Ollama falló: {type(exc).__name__}") from exc
        if not contenido:
            raise LlmError("Ollama devolvió content vacío")
        return contenido


class PlantillaLlm:
    """Texto determinista desde los números. Nunca falla."""

    nombre = "plantilla"
    fuente = "plantilla"

    def generar(self, solicitud: Solicitud) -> str:
        tipo = solicitud.payload.get("tipo", "compra")
        return explicacion_plantilla(tipo, solicitud.payload, solicitud.idioma).model_dump_json()


class FakeLlm:
    """Pruebas: devuelve respuestas fijas (o lanza LlmError si la respuesta es una excepción)."""

    nombre = "fake"
    fuente = "llm"

    def __init__(self, respuesta: "str | Exception | Callable[[Solicitud], str]"):
        self.respuesta = respuesta
        self.llamadas: list[Solicitud] = []

    def generar(self, solicitud: Solicitud) -> str:
        self.llamadas.append(solicitud)
        if isinstance(self.respuesta, Exception):
            raise self.respuesta
        if callable(self.respuesta):
            return self.respuesta(solicitud)
        return self.respuesta


def construir_cadena(settings: Settings) -> list[LlmClient]:
    """workers_ai -> ollama -> plantilla; la plantilla siempre cierra la cadena."""
    cadena: list[LlmClient] = []
    prov = settings.llm_provider.strip().lower()
    if prov == "workers_ai":
        cadena.append(WorkersAiLlm(
            settings.cf_account_id, settings.cf_api_token.get_secret_value(),
            settings.llm_timeout_s,
        ))
    if prov in ("workers_ai", "ollama"):
        cadena.append(OllamaLlm(settings.ollama_url, settings.ollama_model, settings.llm_timeout_s))
    cadena.append(PlantillaLlm())
    return cadena
