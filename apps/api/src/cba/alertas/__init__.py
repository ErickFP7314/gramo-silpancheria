"""API pública de alertas (stock mínimo sin duplicados; abre, actualiza y cierra)."""
from cba.alertas.application.servicio import (
    AlertaVista,
    evaluar_stock_minimo,
    listar_alertas,
    serializar,
)
from cba.alertas.http.router import router

__all__ = ["AlertaVista", "evaluar_stock_minimo", "listar_alertas", "router", "serializar"]
