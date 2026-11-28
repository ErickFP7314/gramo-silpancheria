"""Contexto de negocio leído de data/oficial/*.csv (para `make eval`, sin base de datos)."""
from decimal import Decimal
from pathlib import Path

from cba.ia.domain.contexto import Contexto
from cba.ia.infra.generador import carpeta_oficial_datos, leer_csv


def contexto_desde_csv(carpeta: Path | None = None) -> tuple[Contexto, dict[str, Decimal]]:
    """Devuelve el Contexto y el stock inicial (apertura) por insumo."""
    c = carpeta or carpeta_oficial_datos()
    menu = leer_csv(c / "01_menu.csv")
    recetas: dict[str, dict[str, Decimal]] = {}
    for r in leer_csv(c / "02_recetas.csv"):
        recetas.setdefault(r["id_producto"], {})[r["id_insumo"]] = Decimal(r["cantidad"])
    inv = leer_csv(c / "05_inventario.csv")
    insumos = leer_csv(c / "03_proveedores_insumos.csv")
    ctx = Contexto(
        recetas=recetas,
        minimos={r["id_insumo"]: Decimal(r["stock_minimo"]) for r in inv},
        unidades={r["id_insumo"]: r["unidad"] for r in inv},
        precios={r["id_insumo"]: Decimal(r["costo_unitario_inicial_bs"]) for r in insumos},
        precios_venta={r["id_producto"]: Decimal(r["precio_venta_bs"]) for r in menu},
        nombres_productos={r["id_producto"]: r["nombre"] for r in menu},
        nombres_insumos={r["id_insumo"]: r["nombre"] for r in insumos},
    )
    stock0 = {r["id_insumo"]: Decimal(r["stock_inicial"]) for r in inv}
    return ctx, stock0
