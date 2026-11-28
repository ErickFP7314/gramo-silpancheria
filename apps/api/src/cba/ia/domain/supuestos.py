"""Supuestos declarados de la historia sintética y de las políticas de compra.

Todo lo de aquí es una decisión del equipo (data/sintetico/SUPUESTOS.md), no un dato real.
"""
from datetime import date
from decimal import Decimal

SEMILLA = 20261128
SEMANAS = 12
# Último día de la historia: la víspera de la apertura oficial (28/11/2026).
FIN_HISTORIA = date(2026, 11, 27)
ORIGEN = "sintetico"

# Demanda base por día (platos), decidida el 28/11. Se multiplica por el patrón semanal.
BASE_DIARIA: dict[str, Decimal] = {
    "PROD-01": Decimal("12"),
    "PROD-02": Decimal("3"),
    "PROD-03": Decimal("8"),
    "PROD-04": Decimal("10"),
    "PROD-05": Decimal("6"),
}
# lunes=0 ... domingo=6
PATRON_SEMANAL: tuple[Decimal, ...] = tuple(
    Decimal(x) for x in ("0.8", "0.85", "0.9", "0.95", "1.15", "1.6", "1.6")
)
FACTOR_FERIADO = Decimal("1.3")
# Binomial negativa: media mu, varianza mu + mu^2 / DISPERSION.
DISPERSION = 8

# Precio sintético de la carne: extiende hacia atrás el historial oficial (46 -> 48 el 13/11).
CARNE_ID = "INS-01"
CARNE_PROVEEDOR = "PROV-01"
CARNE_PRECIO_INICIAL = Decimal("0.0460")
CARNE_PRECIO_AJUSTE = Decimal("0.0480")
CARNE_FECHA_AJUSTE = date(2026, 11, 13)

# Vida útil refrigerada (días). Solo lo declarado en SUPUESTOS.md; el resto no se limita.
VIDA_UTIL_DIAS: dict[str, int] = {"INS-01": 3, "INS-11": 7, "INS-07": 5}

# Entrega del proveedor (días): 1 carne y frescos, 2 abarrotes.
PLAZO_ENTREGA_DIAS: dict[str, int] = {
    "INS-01": 1, "INS-03": 1, "INS-04": 1, "INS-07": 1, "INS-08": 1, "INS-09": 1,
    "INS-11": 1, "INS-05": 1, "INS-06": 1,
    "INS-02": 2, "INS-10": 2, "INS-12": 2, "INS-13": 2,
}
PLAZO_POR_DEFECTO = 2
# Días de consumo que cada compra cubre después de llegar (cadencia de pedido).
DIAS_COBERTURA = 2
MULTIPLO_MINIMO_REGLA = Decimal("2")
