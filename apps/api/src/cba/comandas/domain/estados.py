"""Estados de una comanda y sus transiciones (puro).

Pendiente -> En preparación -> Listo -> Entregado, de uno en uno. `cancelada` solo llega
desde la cancelación del pedido, nunca desde la pantalla.
"""
import unicodedata

ORDEN = ("pendiente", "en_preparacion", "listo", "entregado")
ABIERTOS = ("pendiente", "en_preparacion", "listo")
CANCELADA = "cancelada"
AREAS = ("cocina", "barra")


def normalizar(texto: str | None) -> str | None:
    """'En preparación' -> 'en_preparacion'. None si no es un estado de pantalla."""
    if not texto:
        return None
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    valor = sin_tildes.strip().lower().replace("-", "_").replace(" ", "_")
    return valor if valor in ORDEN else None


def es_siguiente(actual: str, destino: str) -> bool:
    if actual not in ORDEN or destino not in ORDEN:
        return False
    return ORDEN.index(destino) == ORDEN.index(actual) + 1


def menos_avanzado(estados: list[str]) -> str | None:
    validos = [e for e in estados if e in ORDEN]
    return min(validos, key=ORDEN.index) if validos else None
