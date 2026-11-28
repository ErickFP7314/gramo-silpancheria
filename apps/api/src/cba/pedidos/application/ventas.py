"""Crear, consultar y cancelar pedidos en vivo. La transacción es del llamador (una por
petición): pedido + ítems + descuento de inventario + alertas + comandas + outbox, o nada.

Idempotencia: `Idempotency-Key` es UNIQUE en la tabla. Si dos peticiones con la misma clave
llegan juntas, la segunda espera en el índice único hasta que la primera hace commit, recibe
la violación dentro de un SAVEPOINT y devuelve el pedido ya creado: nunca descuenta dos veces.

Numeración: el id del pedido es su número visible (101 -> PED-101). Sale de la secuencia de
la tabla, que la importación deja en el último pedido histórico (PED-100).
"""
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from cba import catalogo, comandas, compras, inventario
from cba.pedidos.domain.calculo import (
    consolidar,
    consumo,
    envases,
    normalizar_modalidad,
    total,
)
from cba.pedidos.infra.models import Pedido, PedidoItem
from cba.shared.config import get_settings
from cba.shared.dinero import q2
from cba.shared.errores import ErrorDeDominio

CONFIRMADO = "confirmado"
CANCELADO = "cancelado"
REFERENCIA = "pedido"
_ESTADOS_HISTORICOS = ("pendiente", "en_preparacion", "listo", "entregado")
MAX_CANTIDAD = 999


@dataclass(frozen=True)
class LineaPedidoVista:
    producto_id: str
    nombre: str
    cantidad: int
    precio_unitario: Decimal
    subtotal: Decimal  # exacto; se presenta con q2


@dataclass(frozen=True)
class PedidoVista:
    id: int
    codigo: str
    modalidad: str  # mesa | para_llevar
    mesa: int | None
    estado: str
    total: Decimal
    envases: int
    creado_en: datetime
    items: tuple[LineaPedidoVista, ...]


def _estado(p: Pedido, estados_comandas: list[str]) -> str:
    if p.estado == CANCELADO:
        return CANCELADO
    menos = comandas.menos_avanzado(estados_comandas)
    if menos:
        return menos
    return p.estado if p.estado in _ESTADOS_HISTORICOS else "pendiente"


def _vistas(session: Session, pedidos: list[Pedido]) -> list[PedidoVista]:
    if not pedidos:
        return []
    ids = [p.id for p in pedidos]
    menu = {m.id: m for m in catalogo.listar_menu(session, solo_activos=False)}
    estados = comandas.estados_por_pedido(session, ids)
    items: dict[int, list[PedidoItem]] = {}
    q = (
        select(PedidoItem)
        .where(PedidoItem.pedido_id.in_(ids))
        .order_by(PedidoItem.pedido_id, PedidoItem.producto_id)
    )
    for it in session.scalars(q):
        items.setdefault(it.pedido_id, []).append(it)
    out = []
    for p in pedidos:
        propios = items.get(p.id, [])
        lineas = tuple(
            LineaPedidoVista(
                it.producto_id,
                menu[it.producto_id].nombre if it.producto_id in menu else it.producto_id,
                it.cantidad,
                it.precio_unitario,
                it.precio_unitario * it.cantidad,
            )
            for it in propios
        )
        categorias = {k: v.categoria for k, v in menu.items()}
        n_env = envases(
            {it.producto_id: it.cantidad for it in propios}, categorias,
            p.modalidad == "para_llevar",
        )
        out.append(
            PedidoVista(
                p.id, p.codigo, p.modalidad, p.mesa, _estado(p, estados.get(p.id, [])),
                p.total, n_env, p.creado_en, lineas,
            )
        )
    return out


def _por_clave(session: Session, clave: str) -> Pedido | None:
    return session.scalar(select(Pedido).where(Pedido.idempotency_key == clave))


def _validar_items(items: list[tuple[str, int]]) -> dict[str, int]:
    if not items:
        raise ErrorDeDominio("pedido_vacio", "El pedido no tiene productos.")
    for producto_id, cantidad in items:
        es_entero = isinstance(cantidad, int) and not isinstance(cantidad, bool)
        if not es_entero or cantidad < 1 or cantidad > MAX_CANTIDAD:
            raise ErrorDeDominio(
                "cantidad_invalida", f"Cantidad inválida para {producto_id}: {cantidad}.",
                {"producto_id": producto_id, "minimo": 1, "maximo": MAX_CANTIDAD},
            )
    return consolidar(items)


def crear_pedido(
    session: Session,
    *,
    idempotency_key: str | None,
    modalidad: str,
    mesa: int | None,
    items: list[tuple[str, int]],
    origen: str = "manual",
    creado_por: str | None = None,
) -> tuple[PedidoVista, bool]:
    """Crea el pedido y descuenta su inventario. Devuelve (pedido, creado).

    `creado=False` cuando la clave ya existía: se devuelve el pedido original sin tocar nada.
    """
    clave = (idempotency_key or "").strip()
    if not clave:
        raise ErrorDeDominio(
            "falta_clave", "Falta la cabecera Idempotency-Key.", status=400
        )
    if len(clave) > 80:
        raise ErrorDeDominio("clave_invalida", "Idempotency-Key admite hasta 80 caracteres.")
    previo = _por_clave(session, clave)
    if previo is not None:
        return _vistas(session, [previo])[0], False

    mod = normalizar_modalidad(modalidad)
    if mod is None:
        raise ErrorDeDominio(
            "modalidad_invalida", f"Modalidad '{modalidad}' no existe.",
            {"validas": ["mesa", "llevar"]},
        )
    if mod == "mesa":
        if not isinstance(mesa, int) or not 0 < mesa <= 999:
            raise ErrorDeDominio("mesa_requerida", "Un pedido en mesa necesita su número de mesa.")
    else:
        mesa = None
    lineas = _validar_items(items)

    menu = {m.id: m for m in catalogo.listar_menu(session, solo_activos=False)}
    for producto_id in lineas:
        prod = menu.get(producto_id)
        if prod is None or not prod.activo:
            raise ErrorDeDominio(
                "producto_no_encontrado", f"Producto {producto_id} no existe o no está activo.",
                {"producto_id": producto_id},
            )
    recetas = {
        pid: [(r.insumo_id, r.cantidad) for r in rs]
        for pid, rs in catalogo.recetas_por_producto(session).items()
    }
    precios = {pid: menu[pid].precio_venta for pid in lineas}
    n_envases = envases(lineas, {k: v.categoria for k, v in menu.items()}, mod == "para_llevar")
    consumos = consumo(lineas, recetas, n_envases, get_settings().envase_insumo_id)

    numero = session.scalar(text("SELECT nextval(pg_get_serial_sequence('pedido', 'id'))"))
    codigo = f"PED-{numero:03d}"
    pedido = Pedido(
        id=numero, codigo=codigo, modalidad=mod, mesa=mesa, estado=CONFIRMADO,
        total=q2(total(lineas, precios)), idempotency_key=clave, origen=origen,
        creado_en=datetime.now(UTC),
    )
    try:
        with session.begin_nested():
            session.add(pedido)
            session.flush()
    except IntegrityError:
        previo = _por_clave(session, clave)  # la otra petición con la misma clave ganó
        if previo is not None:
            return _vistas(session, [previo])[0], False
        raise
    for producto_id, cantidad in lineas.items():
        session.add(
            PedidoItem(
                pedido_id=numero, producto_id=producto_id, cantidad=cantidad,
                precio_unitario=precios[producto_id],
            )
        )
    session.flush()

    costos = compras.precios_vigentes(session, preferidos=catalogo.proveedores_preferidos(session))
    inventario.registrar_consumo(
        session, cantidades=consumos, referencia_tipo=REFERENCIA, referencia_id=codigo,
        costos=costos, origen=origen, creado_por=creado_por,
    )
    comandas.crear_para_pedido(
        session,
        pedido_id=numero,
        modalidad=mod,
        mesa=mesa,
        lineas=[
            # el área de destino del menú oficial manda (Platos -> Cocina, Bebidas -> Barra)
            comandas.LineaNueva(pid, menu[pid].nombre, menu[pid].area.lower(), cantidad)
            for pid, cantidad in lineas.items()
        ],
        envases=n_envases,
    )
    return _vistas(session, [pedido])[0], True


def obtener_pedido(session: Session, pedido_id: int) -> PedidoVista:
    p = session.get(Pedido, pedido_id)
    if p is None:
        raise ErrorDeDominio(
            "pedido_no_encontrado", f"Pedido {pedido_id} no existe.",
            {"pedido_id": pedido_id}, status=404,
        )
    return _vistas(session, [p])[0]


def listar_pedidos(session: Session, limite: int = 20) -> list[PedidoVista]:
    """Más nuevo primero."""
    q = select(Pedido).order_by(Pedido.id.desc()).limit(limite)
    return _vistas(session, list(session.scalars(q)))


def cancelar_pedido(
    session: Session, pedido_id: int, creado_por: str | None = None
) -> PedidoVista:
    """Reverso: movimientos `reverso_venta` (nunca borra), comandas canceladas y alertas al
    día (si el saldo vuelve a >= mínimo, la alerta se cierra). Repetirlo no hace nada más."""
    p = session.scalar(
        select(Pedido)
        .where(Pedido.id == pedido_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if p is None:
        raise ErrorDeDominio(
            "pedido_no_encontrado", f"Pedido {pedido_id} no existe.",
            {"pedido_id": pedido_id}, status=404,
        )
    if p.estado == CANCELADO:
        return _vistas(session, [p])[0]
    if p.estado != CONFIRMADO:
        raise ErrorDeDominio(
            "pedido_no_cancelable",
            f"El pedido {p.codigo} es historia importada: no descontó inventario.",
            {"pedido_id": pedido_id, "estado": p.estado}, status=409,
        )
    inventario.revertir_consumo(
        session, referencia_tipo=REFERENCIA, referencia_id=p.codigo, origen=p.origen,
        creado_por=creado_por,
    )
    comandas.cancelar_de_pedido(session, p.id)
    p.estado = CANCELADO
    session.flush()
    return _vistas(session, [p])[0]
