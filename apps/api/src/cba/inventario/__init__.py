"""API pública de inventario. El stock solo cambia por aquí (regla 2)."""
from cba.inventario.application.servicio import (
    MovimientoVista,
    contar_mermas_historicas,
    importar_merma_historica,
    listar_movimientos,
    registrar_saldo_inicial,
    saldo,
    saldo_por_kardex,
    saldos,
)

__all__ = [
    "MovimientoVista",
    "contar_mermas_historicas",
    "importar_merma_historica",
    "listar_movimientos",
    "registrar_saldo_inicial",
    "saldo",
    "saldo_por_kardex",
    "saldos",
]
