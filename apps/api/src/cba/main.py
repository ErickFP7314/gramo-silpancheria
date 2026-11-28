"""Punto de entrada de la API."""
import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from cba.costeo import router as costeo_router
from cba.ia import recomendaciones_router
from cba.ia import router as ia_router
from cba.shared.db import get_engine
from cba.shared.errores import ErrorDeDominio

logger = logging.getLogger(__name__)

app = FastAPI(title="Gramo API", version="0.1.0")


@app.exception_handler(ErrorDeDominio)
def _error_de_dominio(_: Request, exc: ErrorDeDominio) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status,
        content={"error": {"codigo": exc.codigo, "mensaje": exc.mensaje, "detalle": exc.detalle}},
    )


# Mismas rutas con y sin prefijo /api (el contrato de docs/agents/api-y-contratos.md usa /api).
app.include_router(costeo_router)
app.include_router(costeo_router, prefix="/api", include_in_schema=False)
app.include_router(ia_router)
app.include_router(ia_router, prefix="/api", include_in_schema=False)
app.include_router(recomendaciones_router)
app.include_router(recomendaciones_router, prefix="/api", include_in_schema=False)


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
