"""Simulación día a día de una política de compras con lotes FIFO y vencimiento.

Misma demanda real para todas las políticas. Todo en Decimal.
"""
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from decimal import Decimal

CERO = Decimal("0")

# (indice_dia, posicion_de_inventario) -> cantidad a pedir al cierre del día
Politica = Callable[[int, Decimal], Decimal]


@dataclass(frozen=True)
class ResultadoSim:
    quiebres: int  # días con faltante
    faltante: Decimal  # unidades base no servidas
    faltante_bs: Decimal
    merma: Decimal  # unidades base vencidas
    merma_bs: Decimal
    capital_promedio_bs: Decimal  # stock de cierre x costo, promediado
    costo_compras_bs: Decimal
    pedidos: int


def simular(
    politica: Politica,
    demanda: Sequence[Decimal],
    stock_inicial: Decimal,
    plazo: int,
    vida_util: int | None,
    precios: Sequence[Decimal],
) -> ResultadoSim:
    """Orden pedida al cierre del día t llega al inicio del día t+plazo.

    El stock inicial se supone fresco el día 0. Un lote con vida útil v se puede usar
    los días llegada .. llegada+v-1 y el resto se descarta al cierre (merma).
    """
    lotes: list[list] = [[0, stock_inicial]]  # [dia_llegada, cantidad]
    pendientes: dict[int, Decimal] = {}
    quiebres = pedidos = 0
    faltante = faltante_bs = merma = merma_bs = costo = capital = CERO
    for t, d in enumerate(demanda):
        if t in pendientes:
            lotes.append([t, pendientes.pop(t)])
        restante = d
        for lote in lotes:
            usar = min(lote[1], restante)
            lote[1] -= usar
            restante -= usar
            if restante == 0:
                break
        if restante > 0:
            quiebres += 1
            faltante += restante
            faltante_bs += restante * precios[t]
        if vida_util is not None:
            for lote in lotes:
                if t - lote[0] + 1 >= vida_util and lote[1] > 0:
                    merma += lote[1]
                    merma_bs += lote[1] * precios[t]
                    lote[1] = CERO
        lotes = [lo for lo in lotes if lo[1] > 0]
        en_mano = sum((lo[1] for lo in lotes), CERO)
        capital += en_mano * precios[t]
        posicion = en_mano + sum(pendientes.values(), CERO)
        orden = politica(t, posicion)
        if orden > 0:
            pedidos += 1
            costo += orden * precios[t]
            pendientes[t + plazo] = pendientes.get(t + plazo, CERO) + orden
    n = Decimal(len(demanda))
    return ResultadoSim(quiebres, faltante, faltante_bs, merma, merma_bs, capital / n, costo, pedidos)
