"""Datos de negocio que necesitan las funciones puras de la IA (vengan de la base o de CSV)."""
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Contexto:
    recetas: dict[str, dict[str, Decimal]]  # producto -> insumo -> cantidad por plato
    minimos: dict[str, Decimal]  # insumo -> stock mínimo
    unidades: dict[str, str]  # insumo -> g | ml | unid
    precios: dict[str, Decimal]  # insumo -> costo de reposición (Bs por unidad base)
    precios_venta: dict[str, Decimal]  # producto -> precio de venta (Bs)
    nombres_productos: dict[str, str]
    nombres_insumos: dict[str, str]
