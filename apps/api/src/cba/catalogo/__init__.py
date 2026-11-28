"""API pública del catálogo (productos, insumos, recetas)."""
from cba.catalogo.application.servicio import (
    InsumoVista,
    LineaRecetaVista,
    ProductoVista,
    listar_insumos,
    listar_menu,
    obtener_insumo,
    obtener_producto,
    obtener_receta,
    productos_que_usan,
    proveedores_preferidos,
    recetas_por_producto,
    reemplazar_receta,
    upsert_insumo,
    upsert_producto,
)
from cba.catalogo.http.router import router

__all__ = [
    "InsumoVista",
    "LineaRecetaVista",
    "ProductoVista",
    "listar_insumos",
    "listar_menu",
    "obtener_insumo",
    "obtener_producto",
    "obtener_receta",
    "productos_que_usan",
    "proveedores_preferidos",
    "recetas_por_producto",
    "reemplazar_receta",
    "router",
    "upsert_insumo",
    "upsert_producto",
]
