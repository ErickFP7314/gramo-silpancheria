"""API pública de comandas (separar por área, estados, SSE)."""
from cba.comandas.application.servicio import (
    ComandaVista,
    LineaComanda,
    LineaNueva,
    cambiar_estado,
    cancelar_de_pedido,
    crear_para_pedido,
    de_pedido,
    estados_por_pedido,
    listar_abiertas,
    serializar,
)
from cba.comandas.domain.estados import menos_avanzado
from cba.comandas.http.router import router

__all__ = [
    "ComandaVista",
    "LineaComanda",
    "LineaNueva",
    "cambiar_estado",
    "cancelar_de_pedido",
    "crear_para_pedido",
    "de_pedido",
    "estados_por_pedido",
    "listar_abiertas",
    "menos_avanzado",
    "router",
    "serializar",
]
