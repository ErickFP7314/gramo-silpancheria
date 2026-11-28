"""Pedidos: importación de la historia previa a la apertura (crear/cancelar en ventas.py)."""
import re
from collections.abc import Mapping
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select, text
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
    # El id es el número visible: PED-098 se guarda con id 98, así el primer pedido en vivo
    # sale de la secuencia como 101 (PED-101), igual que en el caso oficial.
    m = re.fullmatch(r"PED-(\d+)", codigo)
    numero = int(m.group(1)) if m else None
    if numero is not None and session.get(Pedido, numero) is not None:
        numero = None
    pedido = Pedido(
        id=numero,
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
    _ajustar_secuencia(session)
    return True


def _ajustar_secuencia(session: Session) -> None:
    """Deja la secuencia de pedido.id en el mayor id existente (el próximo será +1)."""
    session.execute(
        text(
            "SELECT setval(pg_get_serial_sequence('pedido', 'id'), "
            "GREATEST((SELECT COALESCE(MAX(id), 0) FROM pedido), 1), "
            "(SELECT COUNT(*) > 0 FROM pedido))"
        )
    )


def contar_pedidos(session: Session, origen: str | None = None) -> int:
    q = select(Pedido.id)
    if origen:
        q = q.where(Pedido.origen == origen)
    return len(list(session.scalars(q)))
