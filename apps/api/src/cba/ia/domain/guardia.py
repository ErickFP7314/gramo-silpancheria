"""Guardia numérica: todo número del texto del LLM debe existir en el payload determinista.

Entiende "1 500,50" y "1,500.50". Una cifra ambigua ("1,500") se acepta si CUALQUIERA de sus
lecturas (1500 o 1.5) coincide con un número del payload. Tolerancia 0,01.
"""
import re
from decimal import Decimal, InvalidOperation

TOLERANCIA = Decimal("0.01")
_SEP_MILES = "   "
_NUMERO = re.compile(r"\d{1,3}(?:[   .,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?")
_MARCA_LISTA = re.compile(r"^\s*\d+[.)]\s+", re.MULTILINE)


def _lecturas(token: str) -> list[Decimal]:
    """Posibles valores de un token numérico según el separador que se asuma."""
    t = token
    for s in _SEP_MILES:
        t = t.replace(s, "")
    puntos, comas = t.count("."), t.count(",")
    cands: list[str] = []
    if puntos and comas:
        dec = "." if t.rfind(".") > t.rfind(",") else ","
        mil = "," if dec == "." else "."
        cands.append(t.replace(mil, "").replace(dec, "."))
    elif puntos + comas == 0:
        cands.append(t)
    else:
        sep = "." if puntos else ","
        if puntos + comas > 1:
            cands.append(t.replace(sep, ""))  # 1.500.000: miles
        else:
            cands.append(t.replace(sep, "."))  # decimal
            if len(t.split(sep)[1]) == 3:
                cands.append(t.replace(sep, ""))  # o miles
    out = []
    for c in cands:
        try:
            out.append(Decimal(c))
        except InvalidOperation:
            continue
    return out


def _tokens(texto: str) -> list[str]:
    return [m.group(0) for m in _NUMERO.finditer(_MARCA_LISTA.sub("", texto))]


def _hojas(x, acc: list[str]) -> None:
    if isinstance(x, dict):
        for v in x.values():
            _hojas(v, acc)
    elif isinstance(x, (list, tuple)):
        for v in x:
            _hojas(v, acc)
    elif x is not None:
        acc.append(str(x))


def numeros_permitidos(payload: dict) -> set[Decimal]:
    hojas: list[str] = []
    _hojas(payload, hojas)
    permitidos: set[Decimal] = set()
    for h in hojas:
        for tok in _tokens(h):
            permitidos.update(_lecturas(tok))
    return permitidos


def numeros_inventados(textos: list[str], payload: dict) -> list[str]:
    """Números del texto que no existen en el payload (vacío = el texto es fiel)."""
    permitidos = numeros_permitidos(payload)
    malos: list[str] = []
    for texto in textos:
        for tok in _tokens(texto):
            if not any(abs(v - p) <= TOLERANCIA for v in _lecturas(tok) for p in permitidos):
                malos.append(tok)
    return malos
