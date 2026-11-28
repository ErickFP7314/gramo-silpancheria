"""GET /alertas y GET /alertas/stream (SSE: alerta.abierta, alerta.actualizada, alerta.cerrada)."""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session

from cba.alertas.application.servicio import CANAL, listar_alertas, serializar
from cba.shared.db import get_session
from cba.shared.sse import respuesta_sse

SesionDep = Annotated[Session, Depends(get_session)]

router = APIRouter(tags=["alertas"])


@router.get("/alertas")
def get_alertas(
    session: SesionDep,
    abiertas: Annotated[bool | None, Query(description="true: abiertas; false: cerradas")] = None,
) -> list[dict[str, Any]]:
    return [serializar(a) for a in listar_alertas(session, abiertas)]


@router.get("/alertas/stream")
def get_alertas_stream(
    last_event_id: Annotated[str | None, Header(alias="Last-Event-ID")] = None,
):
    return respuesta_sse([CANAL], last_event_id)
