"""Punto de entrada de la API."""
import logging

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text

from cba.shared.db import get_engine

logger = logging.getLogger(__name__)

app = FastAPI(title="Gramo API", version="0.1.0")


@app.get("/health")
def health() -> JSONResponse:
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:
        logger.warning("health: base no disponible: %s", type(exc).__name__)
        return JSONResponse(
            status_code=503,
            content={"status": "error", "db": f"error: {type(exc).__name__}"},
        )
    return JSONResponse({"status": "ok", "db": "ok"})
