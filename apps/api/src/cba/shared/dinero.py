"""Dinero y cantidades en Decimal. El redondeo HALF_UP solo se aplica al presentar."""
from decimal import ROUND_HALF_UP, Decimal

GRAMOS_POR_KG = Decimal("1000")
_DOS = Decimal("0.01")
_CUATRO = Decimal("0.0001")


def a_decimal(x: Decimal | int | str) -> Decimal:
    """Convierte a Decimal. Los float se rechazan: arrastran error binario."""
    if isinstance(x, float):
        raise TypeError("float no permitido para dinero; usa str o Decimal")
    return x if isinstance(x, Decimal) else Decimal(x)


def q2(x: Decimal | int | str) -> Decimal:
    """Presenta con 2 decimales, HALF_UP (9.545 -> 9.55)."""
    return a_decimal(x).quantize(_DOS, rounding=ROUND_HALF_UP)


def q4(x: Decimal | int | str) -> Decimal:
    """Presenta con 4 decimales, HALF_UP."""
    return a_decimal(x).quantize(_CUATRO, rounding=ROUND_HALF_UP)


def bs_kg_a_bs_g(precio_bs_kg: Decimal | int | str) -> Decimal:
    """Convierte Bs/kg a Bs/g sin redondear (el dominio trabaja en gramos)."""
    return a_decimal(precio_bs_kg) / GRAMOS_POR_KG


def q1(x: Decimal | int | str) -> Decimal:
    """Presenta con 1 decimal, HALF_UP (margen % de 59.2857 -> 59.3)."""
    return a_decimal(x).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def texto_exacto(x: Decimal | int | str) -> str:
    """Decimal exacto en notación fija, sin ceros de cola ni exponente (440.000 -> "440")."""
    valor = a_decimal(x)
    if valor == 0:
        return "0"
    return format(valor.normalize(), "f")
