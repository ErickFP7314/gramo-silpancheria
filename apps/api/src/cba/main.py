"""Punto de entrada de la API."""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

import cba.shared.eventos  # noqa: F401  (registra el gancho del outbox antes del primer commit)
from cba.alertas import router as alertas_router
from cba.catalogo import router as catalogo_router
from cba.comandas import router as comandas_router
from cba.costeo import router as costeo_router
from cba.ia import recomendaciones_router
from cba.ia import router as ia_router
from cba.inventario import router as inventario_router
from cba.pedidos import router as pedidos_router
from cba.shared.config import get_settings
from cba.shared.db import get_engine
from cba.shared.errores import ErrorDeDominio

logger = logging.getLogger(__name__)

app = FastAPI(title="Gramo API", version="0.1.0")

# La web (otro origen en desarrollo) usa cookies: CORS con credenciales y orígenes explícitos.
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().origenes_cors(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ErrorDeDominio)
def _error_de_dominio(_: Request, exc: ErrorDeDominio) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status,
        content={"error": {"codigo": exc.codigo, "mensaje": exc.mensaje, "detalle": exc.detalle}},
    )


@app.exception_handler(RequestValidationError)
def _error_de_validacion(_: Request, exc: RequestValidationError) -> JSONResponse:
    errores = [
        {"campo": ".".join(str(p) for p in e.get("loc", ())), "mensaje": e.get("msg", "")}
        for e in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "codigo": "validacion",
                "mensaje": "La solicitud no es válida.",
                "detalle": {"errores": errores},
            }
        },
    )


# Mismas rutas con y sin prefijo /api (el contrato de docs/agents/api-y-contratos.md usa /api).
for _router in (
    costeo_router,
    catalogo_router,
    pedidos_router,
    inventario_router,
    alertas_router,
    comandas_router,
    ia_router,
    recomendaciones_router,
):
    app.include_router(_router)
    app.include_router(_router, prefix="/api", include_in_schema=False)


@app.get("/health")
@app.get("/api/health", include_in_schema=False)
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
