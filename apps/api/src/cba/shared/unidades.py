"""Conversión de unidades en el borde: el dominio solo ve g, ml y unid."""
from decimal import Decimal

from cba.shared.dinero import a_decimal
from cba.shared.errores import ErrorDeDominio

UNIDADES_BASE = ("g", "ml", "unid")

# unidad en que viene el precio -> (unidad base que cubre, divisor hasta Bs por unidad base)
_PRECIO = {
    "Bs/kg": ("g", Decimal("1000")),
    "Bs/g": ("g", Decimal("1")),
    "Bs/L": ("ml", Decimal("1000")),
    "Bs/ml": ("ml", Decimal("1")),
    "Bs/u": ("unid", Decimal("1")),
    "Bs/unid": ("unid", Decimal("1")),
}


def precio_a_unidad_base(
    precio: Decimal | int | str, unidad_precio: str, unidad_insumo: str
) -> Decimal:
    """Convierte un precio (p. ej. 56 Bs/kg) a Bs por unidad base del insumo (0.056 Bs/g).

    No redondea. Rechaza combinaciones imposibles (Bs/kg para un insumo en unid).
    """
    if unidad_precio not in _PRECIO:
        raise ErrorDeDominio(
            "unidad_precio_invalida",
            f"Unidad de precio '{unidad_precio}' no reconocida.",
            {"validas": sorted(_PRECIO)},
        )
    base, divisor = _PRECIO[unidad_precio]
    if base != unidad_insumo:
        raise ErrorDeDominio(
            "unidad_incompatible",
            f"'{unidad_precio}' no sirve para un insumo medido en '{unidad_insumo}'.",
            {"unidad_precio": unidad_precio, "unidad_insumo": unidad_insumo},
        )
    valor = a_decimal(precio)
    if valor <= 0:
        raise ErrorDeDominio("precio_invalido", "El precio debe ser mayor que cero.")
    return valor / divisor
