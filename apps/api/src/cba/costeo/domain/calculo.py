"""Costeo puro: Decimal exacto, sin redondear. Se presenta con q2/q1 en el borde."""
from collections.abc import Iterable, Mapping
from decimal import Decimal


class PrecioFaltante(Exception):
    def __init__(self, insumo_id: str):
        super().__init__(f"El insumo {insumo_id} no tiene precio vigente")
        self.insumo_id = insumo_id


def costo_receta(
    lineas: Iterable[tuple[str, Decimal]], precios: Mapping[str, Decimal]
) -> Decimal:
    """Costo de reposición de una receta = suma(cantidad x precio vigente por unidad base)."""
    total = Decimal("0")
    for insumo_id, cantidad in lineas:
        if insumo_id not in precios:
            raise PrecioFaltante(insumo_id)
        total += cantidad * precios[insumo_id]
    return total


def margen_pct(precio_venta: Decimal, costo: Decimal) -> Decimal:
    """Margen bruto % = (precio - costo) / precio x 100, sin redondear."""
    if precio_venta <= 0:
        raise ValueError("precio_venta debe ser mayor que cero")
    return (precio_venta - costo) * 100 / precio_venta
