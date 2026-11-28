"""Regla de stock mínimo (pura, sin base de datos).

Se abre UNA alerta cuando el saldo queda por debajo del mínimo y no hay otra abierta;
mientras siga abierta solo se actualiza su valor; se cierra al volver a >= mínimo.
"""
from decimal import Decimal
from enum import StrEnum


class Accion(StrEnum):
    ABRIR = "abrir"
    ACTUALIZAR = "actualizar"
    CERRAR = "cerrar"
    NADA = "nada"


def decidir(
    saldo: Decimal, minimo: Decimal, hay_abierta: bool, valor_abierta: Decimal | None = None
) -> Accion:
    bajo = saldo < minimo
    if bajo and not hay_abierta:
        return Accion.ABRIR
    if bajo and hay_abierta:
        return Accion.NADA if valor_abierta == saldo else Accion.ACTUALIZAR
    if not bajo and hay_abierta:
        return Accion.CERRAR
    return Accion.NADA
