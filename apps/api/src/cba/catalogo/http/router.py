"""GET /menu: productos activos con precio (string) y área en minúsculas (cocina | barra)."""
from typing import Annotated, Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from cba.catalogo.application.servicio import listar_menu
from cba.shared.db import get_session
from cba.shared.dinero import q2

SesionDep = Annotated[Session, Depends(get_session)]

router = APIRouter(tags=["catalogo"])


@router.get("/menu")
def get_menu(session: SesionDep) -> list[dict[str, Any]]:
    return [
        {
            "id": p.id,
            "nombre": p.nombre,
            "precio": str(q2(p.precio_venta)),
            "area": p.area.lower(),
            "categoria": p.categoria,
        }
        for p in listar_menu(session)
    ]
