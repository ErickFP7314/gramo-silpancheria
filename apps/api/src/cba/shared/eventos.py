"""Outbox transaccional: los eventos se guardan en la MISMA transacción que el cambio.

- `publicar()` solo encola el evento en la sesión. Justo antes del commit, un gancho toma
  `pg_advisory_xact_lock` y los inserta. Así el orden de los id es el orden de commit:
  un lector que avanza con `id > último` nunca salta un evento de una transacción lenta.
- El candado es lo ÚLTIMO que toma cualquier transacción (después de saldos y filas),
  por eso no puede formar un ciclo de espera (sin deadlocks).
- Si la transacción se revierte, los eventos encolados se descartan: nunca se anuncia
  algo que no ocurrió.
- Los lectores (SSE) consultan la tabla por canal; `Last-Event-ID` es el id del outbox.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, DateTime, Index, String, event, func, select, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, Session, mapped_column

from cba.shared.db import Base

_CLAVE = "outbox_pendiente"
# Número fijo del candado de aplicación que ordena las escrituras al outbox.
CANDADO_OUTBOX = 4_040_501


class EventoOutbox(Base):
    __tablename__ = "evento_outbox"
    __table_args__ = (Index("ix_outbox_canal_id", "canal", "id"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    tipo: Mapped[str] = mapped_column(String(40))
    canal: Mapped[str] = mapped_column(String(40))
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    publicado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


@dataclass(frozen=True)
class Evento:
    id: int
    tipo: str
    canal: str
    payload: dict[str, Any]


def publicar(session: Session, *, tipo: str, canal: str, payload: dict[str, Any]) -> None:
    """Encola un evento; se escribe al hacer commit de la transacción del llamador."""
    session.info.setdefault(_CLAVE, []).append((tipo, canal, payload))


@event.listens_for(Session, "before_commit")
def _escribir_pendientes(session: Session) -> None:
    if session.in_nested_transaction():
        return  # un SAVEPOINT no publica: espera al commit real
    pendientes = session.info.pop(_CLAVE, None)
    if not pendientes:
        return
    session.execute(text("SELECT pg_advisory_xact_lock(:k)"), {"k": CANDADO_OUTBOX})
    for tipo, canal, payload in pendientes:
        session.add(EventoOutbox(tipo=tipo, canal=canal, payload=payload))
    session.flush()


@event.listens_for(Session, "after_rollback")
def _descartar_pendientes(session: Session) -> None:
    # Solo se dispara con el ROLLBACK real de la base (no con el de un SAVEPOINT).
    session.info.pop(_CLAVE, None)


def ultimo_id(session: Session) -> int:
    return session.scalar(select(func.coalesce(func.max(EventoOutbox.id), 0))) or 0


def leer_desde(
    session: Session, canales: list[str], despues_de: int, limite: int = 100
) -> list[Evento]:
    q = (
        select(EventoOutbox)
        .where(EventoOutbox.canal.in_(canales), EventoOutbox.id > despues_de)
        .order_by(EventoOutbox.id)
        .limit(limite)
    )
    return [Evento(e.id, e.tipo, e.canal, e.payload) for e in session.scalars(q)]
