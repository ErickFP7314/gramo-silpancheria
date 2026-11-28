"""GET /comandas, PATCH /comandas/{id} y GET /comandas/stream (SSE)."""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from cba.comandas.application.servicio import (
    cambiar_estado,
    canal,
    listar_abiertas,
    serializar,
    validar_area,
)
from cba.comandas.domain.estados import AREAS
from cba.shared.db import get_session
from cba.shared.sse import respuesta_sse

# scope="function": la transacción se confirma ANTES de enviar la respuesta (sin carrera con la lectura siguiente).
SesionDep = Annotated[Session, Depends(get_session, scope="function")]
AreaQuery = Annotated[str | None, Query(description="cocina | barra (sin él, ambas)")]

router = APIRouter(tags=["comandas"])


class EstadoIn(BaseModel):
    estado: str


@router.get("/comandas")
def get_comandas(session: SesionDep, area: AreaQuery = None) -> list[dict[str, Any]]:
    return [serializar(c) for c in listar_abiertas(session, area)]


@router.get("/comandas/stream")
def get_comandas_stream(
    area: AreaQuery = None,
    last_event_id: Annotated[str | None, Header(alias="Last-Event-ID")] = None,
):
    valor = validar_area(area)
    canales = [canal(valor)] if valor else [canal(a) for a in AREAS]
    return respuesta_sse(canales, last_event_id)


@router.patch("/comandas/{comanda_id}")
def patch_comanda(comanda_id: int, body: EstadoIn, session: SesionDep) -> dict[str, Any]:
    return serializar(cambiar_estado(session, comanda_id, body.estado))
