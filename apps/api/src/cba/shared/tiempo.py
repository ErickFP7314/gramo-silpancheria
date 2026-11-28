"""Hora de Bolivia (UTC-4 fijo, sin horario de verano) para presentar fechas en la API."""
from datetime import UTC, datetime, timedelta, timezone

TZ_BOLIVIA = timezone(timedelta(hours=-4))


def iso_bolivia(dt: datetime | None) -> str | None:
    """ISO-8601 con zona -04:00 (lo que pide el contrato de la API)."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.astimezone(TZ_BOLIVIA).isoformat()
