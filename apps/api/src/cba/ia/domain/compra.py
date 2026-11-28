"""Compra recomendada y opciones de precio: aritmética determinista con Decimal.

Ningún número sale de un modelo de lenguaje; el pronóstico entra ya convertido a gramos.
"""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_CEILING, Decimal

from cba.ia.domain.supuestos import DIAS_COBERTURA, PLAZO_POR_DEFECTO

CERO = Decimal("0")
MEDIO = Decimal("0.5")


@dataclass(frozen=True)
class CompraIA:
    cantidad: Decimal
    horizonte_dias: int
    demanda_horizonte: Decimal
    stock_objetivo: Decimal
    tope_vida_util: Decimal | None
    limitada_por_vida_util: bool


def necesidades_por_insumo(
    platos_por_dia: Mapping[str, Sequence[Decimal]],
    recetas: Mapping[str, Mapping[str, Decimal]],
) -> dict[str, list[Decimal]]:
    """Explosión de recetas: platos pronosticados por producto y día -> cantidad por insumo y día."""
    dias = max((len(v) for v in platos_por_dia.values()), default=0)
    out: dict[str, list[Decimal]] = {}
    for pid, platos in platos_por_dia.items():
        for insumo, cant in recetas.get(pid, {}).items():
            acum = out.setdefault(insumo, [CERO] * dias)
            for i, n in enumerate(platos):
                acum[i] += n * cant
    return out


def horizonte_compra(plazo_entrega: int | None, dias_cobertura: int = DIAS_COBERTURA) -> int:
    return (PLAZO_POR_DEFECTO if plazo_entrega is None else plazo_entrega) + dias_cobertura


def compra_recomendada(
    stock: Decimal,
    minimo: Decimal,
    demanda_diaria: Sequence[Decimal],
    horizonte_dias: int,
    vida_util_dias: int | None = None,
) -> CompraIA:
    """Compra = demanda de los próximos `horizonte_dias` + mínimo - stock, nunca negativa.

    Tope por vida útil: lo que ya hay más lo que se compra no puede superar lo que se
    consumirá antes de vencer (demanda de `vida_util_dias`) más el mínimo de seguridad.
    """
    if len(demanda_diaria) < horizonte_dias:
        raise ValueError("el pronóstico no cubre el horizonte de compra")
    demanda = sum(demanda_diaria[:horizonte_dias], CERO)
    objetivo = demanda + minimo
    cantidad = max(CERO, objetivo - stock)
    tope = None
    limitada = False
    if vida_util_dias is not None:
        tope = max(CERO, sum(demanda_diaria[:vida_util_dias], CERO) + minimo - stock)
        if cantidad > tope:
            cantidad, limitada = tope, True
    return CompraIA(cantidad, horizonte_dias, demanda, objetivo, tope, limitada)


@dataclass(frozen=True)
class OpcionPrecio:
    clave: str  # mantener | intermedio | recuperar_margen
    precio: Decimal
    costo: Decimal
    margen_pct: Decimal  # exacto, sin redondear


def _techo_medio_boliviano(x: Decimal) -> Decimal:
    """Sube al múltiplo de 0,50 Bs siguiente (precio redondo de carta)."""
    return (x / MEDIO).to_integral_value(rounding=ROUND_CEILING) * MEDIO


def _margen(precio: Decimal, costo: Decimal) -> Decimal:
    return (precio - costo) * 100 / precio


def opciones_precio(
    precio_actual: Decimal, costo_antes: Decimal, costo_despues: Decimal
) -> list[OpcionPrecio]:
    """Tres opciones deterministas para un plato afectado por un alza de costo.

    No se estima elasticidad: solo se muestra qué margen deja cada precio.
    """
    margen_previo = _margen(precio_actual, costo_antes)
    objetivo = costo_despues * 100 / (100 - margen_previo)
    p_recuperar = max(precio_actual, _techo_medio_boliviano(objetivo))
    p_medio = max(precio_actual, _techo_medio_boliviano((precio_actual + p_recuperar) / 2))
    crudas = [("mantener", precio_actual), ("intermedio", p_medio), ("recuperar_margen", p_recuperar)]
    out: list[OpcionPrecio] = []
    vistos: set[Decimal] = set()
    for clave, p in crudas:
        if p in vistos:
            continue
        vistos.add(p)
        out.append(OpcionPrecio(clave, p, costo_despues, _margen(p, costo_despues)))
    return out
