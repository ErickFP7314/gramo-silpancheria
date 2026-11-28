"""Casos de uso de la IA numérica: compra sugerida y opciones de precio.

La IA PROPONE (estado 'propuesta'); no escribe inventario ni precios (regla 3).
"""
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from functools import lru_cache

from sqlalchemy.orm import Session

from cba import catalogo, compras, inventario
from cba.ia.domain import supuestos as S
from cba.ia.domain.compra import (
    OpcionPrecio,
    compra_recomendada,
    horizonte_compra,
    necesidades_por_insumo,
    opciones_precio,
)
from cba.ia.domain.contexto import Contexto
from cba.ia.domain.regla import regla_compra_tradicional, regla_precio_tradicional
from cba.ia.infra import pronostico as pr
from cba.ia.infra.generador import generar_desde_oficial, leer_ventas
from cba.shared.errores import ErrorDeDominio
from cba.shared.unidades import precio_a_unidad_base

AVISO = (
    "Pronóstico calculado sobre historia SINTÉTICA (origen='sintetico'), no sobre ventas "
    "reales. Es una propuesta: la aprueba una persona."
)
CERO = Decimal("0")


@dataclass(frozen=True)
class Sugerencia:
    insumo_id: str
    nombre: str
    unidad: str
    stock: Decimal
    stock_minimo: Decimal
    precio_unitario: Decimal
    modelo: str
    fecha_base: date
    plazo_entrega: int
    vida_util: int | None
    ia_cantidad: Decimal
    ia_costo: Decimal
    horizonte_dias: int
    demanda_horizonte: Decimal
    stock_objetivo: Decimal
    tope_vida_util: Decimal | None
    limitada_por_vida_util: bool
    demanda_diaria: list[tuple[date, Decimal]]
    trad_cantidad: Decimal
    trad_costo: Decimal
    pronostico_platos: dict[str, list[pr.Punto]]
    precio_anterior: Decimal | None
    opciones_precio: dict[str, list[OpcionPrecio]]
    nombres_productos: dict[str, str]


@lru_cache(maxsize=1)
def _ventas_sinteticas() -> tuple:
    """Lee data/sintetico; si el archivo no existe, la genera en memoria con la misma semilla."""
    try:
        filas = leer_ventas()
    except FileNotFoundError:
        filas = generar_desde_oficial().ventas
    return tuple(tuple(f.items()) for f in filas)


def historia_df():
    return pr.serie_a_df([dict(f) for f in _ventas_sinteticas()])


@lru_cache(maxsize=16)
def _pronostico(modelo: str, horizonte: int) -> dict[str, list[pr.Punto]]:
    df = historia_df()
    if modelo == "PromedioMovil":
        return pr.promedio_movil_mismo_dia(df, horizonte)
    return pr.pronosticar(df, horizonte, modelo)


def contexto_desde_db(session: Session) -> tuple[Contexto, dict[str, Decimal]]:
    menu = catalogo.listar_menu(session)
    insumos = catalogo.listar_insumos(session)
    recetas = {
        pid: {ln.insumo_id: ln.cantidad for ln in lineas}
        for pid, lineas in catalogo.recetas_por_producto(session).items()
    }
    precios = compras.precios_vigentes(session, None, catalogo.proveedores_preferidos(session))
    ctx = Contexto(
        recetas=recetas,
        minimos={i.id: i.stock_minimo for i in insumos},
        unidades={i.id: i.unidad for i in insumos},
        precios=dict(precios),
        precios_venta={p.id: p.precio_venta for p in menu},
        nombres_productos={p.id: p.nombre for p in menu},
        nombres_insumos={i.id: i.nombre for i in insumos},
    )
    return ctx, inventario.saldos(session)


def _costo(receta: dict[str, Decimal], precios: dict[str, Decimal]) -> Decimal:
    return sum((c * precios[i] for i, c in receta.items()), CERO)


def sugerir_compra(
    ctx: Contexto,
    insumo_id: str,
    stock: Decimal,
    *,
    modelo: str = "AutoETS",
    fecha_base: date | None = None,
    precio_anterior: Decimal | None = None,
    precio_nuevo: Decimal | None = None,
) -> Sugerencia:
    """Función de aplicación pura (sin base de datos): todo el contexto entra por parámetro.

    `fecha_base` es el cierre del día desde el que se compra; el pronóstico cubre los días
    siguientes. Por defecto es la jornada de la demo (28/11/2026), día siguiente a la historia.
    """
    if insumo_id not in ctx.minimos:
        raise ErrorDeDominio(
            "insumo_desconocido", f"El insumo {insumo_id} no existe.", {"insumo_id": insumo_id},
            status=404,
        )
    if stock < 0:
        raise ErrorDeDominio("stock_invalido", "El stock no puede ser negativo.")
    base = fecha_base or (S.FIN_HISTORIA + timedelta(days=1))
    desfase = (base - S.FIN_HISTORIA).days  # días de historia sin dato antes del primer día a comprar
    if desfase < 0:
        raise ErrorDeDominio("fecha_invalida", "La fecha base es anterior al fin de la historia.")
    plazo = S.PLAZO_ENTREGA_DIAS.get(insumo_id, S.PLAZO_POR_DEFECTO)
    vida = S.VIDA_UTIL_DIAS.get(insumo_id)
    horizonte = horizonte_compra(plazo)
    fc = _pronostico(modelo, desfase + horizonte)
    usan = [pid for pid, rec in ctx.recetas.items() if insumo_id in rec]
    platos = {pid: [p.valor for p in fc[pid][desfase:]] for pid in usan if pid in fc}
    necesidad = necesidades_por_insumo(platos, ctx.recetas).get(insumo_id, [CERO] * horizonte)
    minimo = ctx.minimos[insumo_id]
    compra = compra_recomendada(stock, minimo, necesidad, horizonte, vida)
    precio = ctx.precios[insumo_id]
    fechas = [base + timedelta(days=k + 1) for k in range(horizonte)]
    # Opciones de precio: solo si hay un cambio de costo del insumo (real o hipotético).
    antes = precio_anterior if precio_anterior is not None else precio
    despues = precio_nuevo if precio_nuevo is not None else precio
    opciones: dict[str, list[OpcionPrecio]] = {}
    if antes != despues:
        for pid in usan:
            rec = ctx.recetas[pid]
            c_antes = _costo(rec, {**ctx.precios, insumo_id: antes})
            c_desp = _costo(rec, {**ctx.precios, insumo_id: despues})
            opciones[pid] = opciones_precio(
                regla_precio_tradicional(ctx.precios_venta[pid]), c_antes, c_desp
            )
    return Sugerencia(
        insumo_id=insumo_id,
        nombre=ctx.nombres_insumos.get(insumo_id, insumo_id),
        unidad=ctx.unidades[insumo_id],
        stock=stock,
        stock_minimo=minimo,
        precio_unitario=precio if precio_nuevo is None else precio_nuevo,
        modelo=modelo,
        fecha_base=base,
        plazo_entrega=plazo,
        vida_util=vida,
        ia_cantidad=compra.cantidad,
        ia_costo=compra.cantidad * (precio if precio_nuevo is None else precio_nuevo),
        horizonte_dias=horizonte,
        demanda_horizonte=compra.demanda_horizonte,
        stock_objetivo=compra.stock_objetivo,
        tope_vida_util=compra.tope_vida_util,
        limitada_por_vida_util=compra.limitada_por_vida_util,
        demanda_diaria=list(zip(fechas, necesidad[:horizonte], strict=True)),
        trad_cantidad=regla_compra_tradicional(stock, minimo),
        trad_costo=regla_compra_tradicional(stock, minimo)
        * (precio if precio_nuevo is None else precio_nuevo),
        pronostico_platos={pid: fc_[desfase:] for pid, fc_ in fc.items() if pid in usan},
        precio_anterior=precio_anterior,
        opciones_precio=opciones,
        nombres_productos=ctx.nombres_productos,
    )


def compra_sugerida(
    session: Session,
    insumo_id: str,
    stock: Decimal | None = None,
    *,
    modelo: str = "AutoETS",
    fecha_base: date | None = None,
    precio_nuevo: Decimal | None = None,
    unidad_precio: str = "Bs/kg",
) -> Sugerencia:
    """Compra sugerida con el stock real de la base, o con `stock` explícito (escenarios)."""
    ctx, saldos = contexto_desde_db(session)
    if insumo_id not in ctx.minimos:
        raise ErrorDeDominio(
            "insumo_desconocido", f"El insumo {insumo_id} no existe.", {"insumo_id": insumo_id},
            status=404,
        )
    actual = saldos.get(insumo_id, CERO) if stock is None else stock
    # Precio anterior real: el último precio aplicado distinto del vigente.
    vigente = ctx.precios.get(insumo_id)
    anterior = None
    for p in reversed(compras.historial_precios(session, insumo_id)):
        if p.estado == "aplicado" and p.precio_unitario != vigente:
            anterior = p.precio_unitario
            break
    nuevo = None
    if precio_nuevo is not None:
        nuevo = precio_a_unidad_base(precio_nuevo, unidad_precio, ctx.unidades[insumo_id])
        anterior = vigente
    return sugerir_compra(
        ctx, insumo_id, actual, modelo=modelo, fecha_base=fecha_base,
        precio_anterior=anterior, precio_nuevo=nuevo,
    )
