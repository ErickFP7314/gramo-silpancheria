"""Método tradicional (sin IA): min-max con 2x el mínimo y precio fijo hasta la revisión mensual."""
from decimal import Decimal

from cba.ia.domain.supuestos import MULTIPLO_MINIMO_REGLA

CERO = Decimal("0")


def regla_compra_tradicional(stock: Decimal, minimo: Decimal) -> Decimal:
    """Si el stock cae bajo el mínimo, repone hasta 2x el mínimo; si no, no compra."""
    if stock >= minimo:
        return CERO
    return MULTIPLO_MINIMO_REGLA * minimo - stock


def regla_precio_tradicional(precio_actual: Decimal) -> Decimal:
    """El precio de venta no cambia hasta la revisión mensual."""
    return precio_actual
