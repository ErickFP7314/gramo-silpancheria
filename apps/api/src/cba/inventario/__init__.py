"""API pública de inventario. El stock solo cambia por aquí (regla 2)."""
from cba.inventario.application.consultas import (
    MovimientoKardex,
    SaldoDetalle,
    kardex,
    saldos_detalle,
)
from cba.inventario.application.lotes import (
    CambioSaldo,
    registrar_consumo,
    revertir_consumo,
)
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
from cba.inventario.http.router import router

__all__ = [
    "CambioSaldo",
    "MovimientoKardex",
    "MovimientoVista",
    "SaldoDetalle",
    "contar_mermas_historicas",
    "importar_merma_historica",
    "kardex",
    "listar_movimientos",
    "registrar_consumo",
    "registrar_saldo_inicial",
    "revertir_consumo",
    "router",
    "saldo",
    "saldo_por_kardex",
    "saldos",
    "saldos_detalle",
]
