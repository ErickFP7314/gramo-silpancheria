"""Puerto del LLM y esquema validado de la explicación (F09).

El LLM recibe SOLO los números ya calculados y devuelve este JSON; no calcula nada.
"""
import json
import re
from dataclasses import dataclass
from typing import Protocol

from pydantic import BaseModel, Field, ValidationError, model_validator

IDIOMAS = ("es", "en")


class LlmError(Exception):
    """Falla de un proveedor (red, credenciales, respuesta vacía o ilegible)."""


@dataclass(frozen=True)
class Solicitud:
    """Lo que ve un proveedor: mensajes ya armados, y el payload para la plantilla."""

    messages: list[dict[str, str]]
    payload: dict
    idioma: str


class LlmClient(Protocol):
    nombre: str
    fuente: str  # 'llm' | 'local' | 'plantilla'

    def generar(self, solicitud: Solicitud) -> str:
        """Devuelve el texto crudo de la respuesta (JSON). Lanza LlmError si falla."""
        ...


class Opcion(BaseModel):
    titulo: str = Field(min_length=1)
    accion: str = Field(min_length=1)
    justificacion: str = Field(min_length=1)
    riesgo: str = Field(min_length=1)


class Explicacion(BaseModel):
    resumen: str = Field(min_length=1)
    opciones: list[Opcion] = Field(min_length=1)
    recomendada: str = Field(min_length=1)  # título de una de las opciones
    advertencias: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _recomendada_existe(self) -> "Explicacion":
        titulos = {o.titulo.strip().lower() for o in self.opciones}
        if self.recomendada.strip().lower() not in titulos:
            raise ValueError("recomendada debe ser el título de una opción")
        return self

    def textos(self) -> list[str]:
        out = [self.resumen, self.recomendada, *self.advertencias]
        for o in self.opciones:
            out += [o.titulo, o.accion, o.justificacion, o.riesgo]
        return out

    def a_texto(self, idioma: str) -> str:
        rec = "Recomendada" if idioma == "es" else "Recommended"
        riesgo = "Riesgo" if idioma == "es" else "Risk"
        lineas = [self.resumen, ""]
        for o in self.opciones:
            lineas.append(f"- {o.titulo}: {o.accion} {o.justificacion} ({riesgo}: {o.riesgo})")
        lineas += ["", f"{rec}: {self.recomendada}"]
        lineas += [f"! {a}" for a in self.advertencias]
        return "\n".join(lineas)


def parsear_explicacion(crudo: str) -> Explicacion:
    """Extrae el JSON (tolera ```json ... ```) y lo valida. Lanza LlmError si no sirve."""
    if not crudo or not crudo.strip():
        raise LlmError("respuesta vacía")
    t = crudo.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    ini, fin = t.find("{"), t.rfind("}")
    if ini < 0 or fin < ini:
        raise LlmError("la respuesta no contiene JSON")
    try:
        return Explicacion.model_validate(json.loads(t[ini : fin + 1]))
    except (json.JSONDecodeError, ValidationError) as exc:
        raise LlmError(f"JSON inválido: {type(exc).__name__}") from exc
