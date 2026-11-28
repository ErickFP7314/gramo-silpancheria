"""API pública de costeo: costo de reposición, márgenes y recálculo al cambiar un precio."""
from cba.costeo.application.servicio import (
    FilaCosto,
    ResultadoPrecio,
    costo_producto,
    registrar_precio_y_recalcular,
    tabla_margenes,
)
from cba.costeo.http.router import router

__all__ = [
    "FilaCosto",
    "ResultadoPrecio",
    "costo_producto",
    "registrar_precio_y_recalcular",
    "router",
    "tabla_margenes",
]
