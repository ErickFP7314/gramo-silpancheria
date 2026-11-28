"""Cálculo puro de un pedido: total, envases y consumo de insumos por receta.

Sin base de datos ni redondeo: el total exacto se redondea (HALF_UP) solo al persistirlo
como total de documento y al presentarlo.
"""
from collections.abc import Iterable, Mapping
from decimal import Decimal

PLATOS = "Platos"


def normalizar_modalidad(texto: str | None) -> str | None:
    """'mesa' | 'llevar' | 'para_llevar' | 'Para llevar' -> 'mesa' o 'para_llevar'."""
    valor = (texto or "").strip().lower().replace(" ", "_")
    if valor == "mesa":
        return "mesa"
    if valor in ("llevar", "para_llevar"):
        return "para_llevar"
    return None


def consolidar(items: Iterable[tuple[str, int]]) -> dict[str, int]:
    """Suma líneas repetidas del mismo producto (conserva el orden de aparición)."""
    out: dict[str, int] = {}
    for producto_id, cantidad in items:
        out[producto_id] = out.get(producto_id, 0) + cantidad
    return out


def total(items: Mapping[str, int], precios: Mapping[str, Decimal]) -> Decimal:
    return sum((precios[p] * cantidad for p, cantidad in items.items()), Decimal("0"))


def envases(items: Mapping[str, int], categorias: Mapping[str, str], para_llevar: bool) -> int:
    """1 envase por PLATO para llevar; las bebidas nunca llevan envase."""
    if not para_llevar:
        return 0
    return sum(c for p, c in items.items() if categorias.get(p) == PLATOS)


def consumo(
    items: Mapping[str, int],
    recetas: Mapping[str, list[tuple[str, Decimal]]],
    n_envases: int,
    envase_id: str,
) -> dict[str, Decimal]:
    """Insumo -> cantidad a descontar (unidad base) = receta x cantidad, más los envases."""
    out: dict[str, Decimal] = {}
    for producto_id, cantidad in items.items():
        for insumo_id, por_unidad in recetas.get(producto_id, []):
            out[insumo_id] = out.get(insumo_id, Decimal("0")) + por_unidad * cantidad
    if n_envases:
        out[envase_id] = out.get(envase_id, Decimal("0")) + Decimal(n_envases)
    return out
