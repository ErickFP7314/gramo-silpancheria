"""API pública del módulo IA numérica (pronóstico, compras, evaluación).

La IA propone; nunca escribe inventario ni precios (regla 3).
"""
from cba.ia.application.servicio import Sugerencia, compra_sugerida, sugerir_compra
from cba.ia.domain.regla import regla_compra_tradicional, regla_precio_tradicional
from cba.ia.http.recomendaciones import router as recomendaciones_router
from cba.ia.http.router import router

__all__ = [
    "Sugerencia",
    "compra_sugerida",
    "regla_compra_tradicional",
    "recomendaciones_router",
    "regla_precio_tradicional",
    "router",
    "sugerir_compra",
]
