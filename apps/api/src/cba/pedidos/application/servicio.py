"""Pedidos. En F01 solo la importación de historia; F04/F03 agregan crear/cancelar."""
from collections.abc import Mapping
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from cba.pedidos.infra.models import Pedido, PedidoItem


def importar_pedido_historico(
    session: Session,
    *,
    codigo: str,
    creado_en: datetime,
    modalidad: str,
    mesa: int | None,
    estado: str,
    items: Mapping[str, tuple[int, Decimal]],
    origen: str = "oficial",
) -> bool:
    """Guarda un pedido anterior a la apertura. NO toca inventario. Idempotente por código.

    `items`: producto_id -> (cantidad, precio_unitario). El total es la suma exacta.
    """
    if session.scalar(select(Pedido.id).where(Pedido.codigo == codigo)) is not None:
        return False
    total = sum((cant * precio for cant, precio in items.values()), Decimal("0"))
    pedido = Pedido(
        codigo=codigo,
        creado_en=creado_en,
        modalidad=modalidad,
        mesa=mesa,
        estado=estado,
        total=total,
        origen=origen,
    )
    session.add(pedido)
    session.flush()
    for producto_id, (cantidad, precio) in items.items():
        session.add(
            PedidoItem(
                pedido_id=pedido.id,
                producto_id=producto_id,
                cantidad=cantidad,
                precio_unitario=precio,
            )
        )
    session.flush()
    return True


def contar_pedidos(session: Session, origen: str | None = None) -> int:
    q = select(Pedido.id)
    if origen:
        q = q.where(Pedido.origen == origen)
    return len(list(session.scalars(q)))
