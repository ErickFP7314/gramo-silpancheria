"""SSE sobre el outbox: reenvío desde Last-Event-ID, latido y reintento sugerido.

Formato: `id: <id del outbox>\\nevent: <tipo>\\ndata: <json>\\n\\n`. Un cliente que reconecta
manda `Last-Event-ID` y recibe todo lo que se perdió (el outbox guarda la historia).
Sin `Last-Event-ID` empieza desde el último evento (el cliente ya pidió el estado por GET).
El latido es un comentario (`: latido`) cada `sse_heartbeat_s` segundos: los proxies y los
túneles cortan conexiones mudas, y EventSource ignora los comentarios.
"""
import json
import logging

import anyio
from sqlalchemy.orm import Session
from sse_starlette import EventSourceResponse, ServerSentEvent
from starlette.concurrency import run_in_threadpool

from cba.shared import eventos
from cba.shared.config import get_settings
from cba.shared.db import get_engine

logger = logging.getLogger(__name__)
_SEP = "\n"
_LOTE = 100


def _leer(canales: list[str], cursor: int) -> list[eventos.Evento]:
    with Session(get_engine()) as s:
        return eventos.leer_desde(s, canales, cursor, _LOTE)


def _ultimo() -> int:
    with Session(get_engine()) as s:
        return eventos.ultimo_id(s)


def cursor_de(last_event_id: str | None) -> int | None:
    """Id numérico del header Last-Event-ID (None si falta o no es válido)."""
    try:
        valor = int((last_event_id or "").strip())
    except ValueError:
        return None
    return valor if valor >= 0 else None


def _latido() -> ServerSentEvent:
    return ServerSentEvent(comment="latido", sep=_SEP)


def respuesta_sse(canales: list[str], last_event_id: str | None) -> EventSourceResponse:
    cfg = get_settings()

    async def flujo():
        cursor = cursor_de(last_event_id)
        if cursor is None:
            cursor = await run_in_threadpool(_ultimo)
        # Primer byte inmediato: el proxy entrega cabeceras y el navegador dispara "open".
        yield ServerSentEvent(comment="conectado", retry=cfg.sse_retry_ms, sep=_SEP)
        while True:
            try:
                filas = await run_in_threadpool(_leer, canales, cursor)
            except Exception as exc:  # base caída: se corta y el cliente reconecta
                logger.warning("sse: no se pudo leer el outbox: %s", type(exc).__name__)
                return
            for e in filas:
                cursor = e.id
                yield ServerSentEvent(
                    data=json.dumps(e.payload, ensure_ascii=False, separators=(",", ":")),
                    event=e.tipo,
                    id=str(e.id),
                    sep=_SEP,
                )
            if len(filas) < _LOTE:
                await anyio.sleep(cfg.sse_poll_s)

    return EventSourceResponse(
        flujo(),
        ping=cfg.sse_heartbeat_s,
        ping_message_factory=_latido,
        headers={"Cache-Control": "no-cache"},
        sep=_SEP,
    )
