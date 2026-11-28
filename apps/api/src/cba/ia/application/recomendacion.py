"""Recomendaciones explicadas con aprobación humana (F09).

Flujo: números deterministas (F08) -> LLM explica (JSON validado + guardia numérica) ->
se guarda en estado 'propuesta' -> una persona aprueba, edita o rechaza (auditado).
Aprobar NO ejecuta nada: ni compra ni cambia precios (regla 3, `ia-no-ejecuta`).
"""
import json
import logging
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from cba.ia.application.servicio import Sugerencia, compra_sugerida
from cba.ia.domain.guardia import numeros_inventados
from cba.ia.domain.llm import (
    IDIOMAS,
    Explicacion,
    LlmClient,
    LlmError,
    Solicitud,
    parsear_explicacion,
)
from cba.ia.domain.plantilla import explicacion_plantilla
from cba.ia.http.router import compra_a_dict
from cba.ia.infra.models import Recomendacion, RecomendacionAuditoria
from cba.shared.dinero import q1, q2
from cba.shared.errores import ErrorDeDominio

logger = logging.getLogger(__name__)

PROMPT_VERSION = "recomendacion_v1"
INSUMOS_ESCENARIO = ("INS-01", "INS-11")
ESTADOS = ("propuesta", "aprobada", "editada", "rechazada")
# Código de etiqueta que consume la UI; el texto legible va en etiqueta_texto.
_CODIGO = {"mantener": "actual", "intermedio": "intermedio", "recuperar_margen": "recupera_margen"}
_ETIQUETAS = {
    "es": {"mantener": "Mantener precio", "intermedio": "Subida intermedia",
           "recuperar_margen": "Recuperar margen"},
    "en": {"mantener": "Hold price", "intermedio": "Intermediate raise",
           "recuperar_margen": "Recover margin"},
}
_REGLA = {
    "es": "Min-max: si el stock {s} está bajo el mínimo {m}, repone hasta 2x el mínimo; precio fijo.",
    "en": "Min-max: if stock {s} is below the minimum {m}, restock up to 2x the minimum; fixed price.",
}
_ADV_DESCARTE = {
    "es": "La explicación del LLM contenía números que no están en los cálculos y se descartó; "
          "se muestra la versión determinista.",
    "en": "The LLM explanation contained numbers not present in the calculations and was "
          "discarded; the deterministic version is shown.",
}


def _prompt() -> tuple[str, str]:
    texto = (Path(__file__).parents[1] / "prompts" / f"{PROMPT_VERSION}.md").read_text("utf-8")
    sistema, usuario = texto.split("## USER", 1)
    return sistema.replace("## SYSTEM", "", 1).strip(), usuario.strip()


def _mensajes(tipo: str, motivo: str, payload: dict, idioma: str) -> list[dict[str, str]]:
    sistema, usuario = _prompt()
    datos = json.dumps(payload, ensure_ascii=False, indent=1)
    return [
        {"role": "system", "content": sistema},
        {"role": "user", "content": usuario.format(idioma=idioma, tipo=tipo, motivo=motivo,
                                                    datos=datos)},
    ]


def construir_payload(s: Sugerencia, tipo: str, motivo: str, idioma: str) -> dict:
    """Solo números ya calculados (strings decimales, redondeo HALF_UP al presentar)."""
    precios = []
    for pid, ops in s.opciones_precio.items():
        for o in ops:
            precios.append({
                "producto_id": pid,
                "nombre": s.nombres_productos.get(pid, pid),
                "opcion": o.clave,
                "etiqueta": _CODIGO.get(o.clave, o.clave),
                "etiqueta_texto": _ETIQUETAS[idioma].get(o.clave, o.clave),
                "precio": str(q2(o.precio)),
                "costo": str(q2(o.costo)),
                "margen": str(q1(o.margen_pct)),
            })
    stock, minimo = str(q1(s.stock)), str(q1(s.stock_minimo))
    return {
        "tipo": tipo,
        "motivo": motivo,
        "insumo": {"id": s.insumo_id, "nombre": s.nombre, "unidad": s.unidad},
        "stock": stock,
        "minimo": minimo,
        "regla": {
            "cantidad": str(q1(s.trad_cantidad)),
            "costo": str(q2(s.trad_costo)),
            "explicacion_corta": _REGLA[idioma].format(s=stock, m=minimo),
        },
        "ia": {
            "cantidad": str(q1(s.ia_cantidad)),
            "costo": str(q2(s.ia_costo)),
            "pronostico": [
                {"fecha": f.isoformat(), "cantidad": str(q1(c))} for f, c in s.demanda_diaria
            ],
            "vida_util_dias": s.vida_util,
            "horizonte_dias": s.horizonte_dias,
            "demanda_horizonte": str(q1(s.demanda_horizonte)),
            "stock_objetivo": str(q1(s.stock_objetivo)),
            "plazo_entrega_dias": s.plazo_entrega,
            "limitada_por_vida_util": s.limitada_por_vida_util,
            "modelo": s.modelo,
        },
        "costo_insumo": {
            "anterior": None if s.precio_anterior is None else str(s.precio_anterior.normalize()),
            "actual": str(s.precio_unitario.normalize()),
            "unidad": f"Bs/{s.unidad}",
        },
        "precios": precios,
    }


def explicar(
    cadena: list[LlmClient], tipo: str, motivo: str, payload: dict, idioma: str
) -> tuple[Explicacion, str, list[str]]:
    """(explicación, fuente, avisos). Recorre la cadena; la plantilla es el último recurso."""
    solicitud = Solicitud(_mensajes(tipo, motivo, payload, idioma), payload, idioma)
    avisos: list[str] = []
    for cliente in cadena:
        if cliente.fuente == "plantilla":
            break
        try:
            expl = parsear_explicacion(cliente.generar(solicitud))
        except LlmError as exc:
            logger.warning("LLM %s no disponible: %s", cliente.nombre, exc)
            continue
        malos = numeros_inventados(expl.textos(), payload)
        if malos:
            logger.warning("LLM %s: guardia numérica descartó el texto (%d cifras)",
                           cliente.nombre, len(malos))
            avisos.append(_ADV_DESCARTE[idioma])
            break
        return expl, cliente.fuente, avisos
    return explicacion_plantilla(tipo, payload, idioma), "plantilla", avisos


def _auditar(session: Session, rec: Recomendacion, accion: str, quien: str,
             cambios: dict | None) -> None:
    session.add(RecomendacionAuditoria(
        recomendacion_id=rec.id, accion=accion, quien=quien, cambios=cambios,
    ))


def _resultado(rec: Recomendacion) -> dict | None:
    """Lo decidido: la IA tal cual (aprobada) o la cantidad editada. Otro estado: None."""
    p = rec.payload
    if rec.estado == "aprobada":
        return {"cantidad": p["ia"]["cantidad"], "costo": p["ia"]["costo"]}
    if rec.estado == "editada" and rec.tipo == "compra" and rec.cambios:
        cantidad = Decimal(rec.cambios["cantidad"])
        unitario = Decimal(p["costo_insumo"]["actual"])
        return {"cantidad": str(q1(cantidad)), "costo": str(q2(cantidad * unitario))}
    return None


def vista(session: Session, rec: Recomendacion) -> dict:
    """Forma que consume la web: números del payload + explicación + auditoría."""
    p = rec.payload
    aud = session.scalars(
        select(RecomendacionAuditoria)
        .where(RecomendacionAuditoria.recomendacion_id == rec.id)
        .order_by(RecomendacionAuditoria.id)
    ).all()
    expl_json = rec.explicacion_json or {}
    return {
        "id": rec.id,
        "tipo": rec.tipo,
        "estado": rec.estado,
        "insumo_id": p["insumo"]["id"],
        "nombre": p["insumo"]["nombre"],
        "compra": p.get("compra"),
        "resultado": _resultado(rec),
        "insumo": p["insumo"],
        "stock": p["stock"],
        "minimo": p["minimo"],
        "regla": p["regla"],
        "ia": p["ia"],
        "precios": [
            {k: x[k] for k in ("producto_id", "nombre", "opcion", "precio", "costo", "margen",
                               "etiqueta", "etiqueta_texto")}
            for x in p["precios"]
        ],
        "motivo": p.get("motivo"),
        "explicacion": rec.explicacion,
        "explicacion_estructurada": expl_json.get("explicacion"),
        "explicacion_fuente": rec.explicacion_fuente,
        "aviso": " ".join(expl_json.get("avisos", [])) or None,
        "idioma": rec.idioma,
        "origen_datos": rec.origen,
        "creada_en": rec.creada_en.isoformat() if rec.creada_en else None,
        "decidida_en": rec.decidida_en.isoformat() if rec.decidida_en else None,
        "decidida_por": rec.decidida_por,
        "cambios": rec.cambios,
        "auditoria": [
            {"accion": a.accion, "quien": a.quien, "cuando": a.cuando.isoformat(),
             "cambios": a.cambios}
            for a in aud
        ],
    }


def _crear_una(
    session: Session, s: Sugerencia, tipo: str, motivo: str, idioma: str,
    cadena: list[LlmClient],
) -> Recomendacion:
    payload = construir_payload(s, tipo, motivo, idioma)
    expl, fuente, avisos = explicar(cadena, tipo, motivo, payload, idioma)
    # La salida completa de compra-sugerida se guarda aparte: no entra a la guardia.
    payload = {**payload, "compra": compra_a_dict(s)}
    rec = Recomendacion(
        tipo=tipo, insumo_id=s.insumo_id, producto_id=None, payload=payload,
        explicacion=expl.a_texto(idioma),
        explicacion_json={"explicacion": expl.model_dump(), "avisos": avisos},
        explicacion_fuente=fuente, prompt_version=PROMPT_VERSION, idioma=idioma,
        estado="propuesta", origen="sintetico",
    )
    session.add(rec)
    session.flush()
    _auditar(session, rec, "crear", "sistema", {"motivo": motivo})
    return rec


def recomendar(
    session: Session, motivo: str, insumo_id: str | None, idioma: str,
    cadena: list[LlmClient],
) -> list[dict]:
    """Crea recomendaciones de compra en 'propuesta' (con opciones de precio si hubo alza).

    Sin insumo_id crea INS-01 e INS-11; la primera de la lista es la de INS-01.
    """
    if idioma not in IDIOMAS:
        raise ErrorDeDominio("idioma_invalido", "El idioma debe ser 'es' o 'en'.")
    ids = (insumo_id,) if insumo_id else INSUMOS_ESCENARIO
    creadas: list[Recomendacion] = []
    for iid in ids:
        s = compra_sugerida(session, iid)
        creadas.append(_crear_una(session, s, "compra", motivo, idioma, cadena))
    session.flush()
    return [vista(session, r) for r in creadas]


def _obtener(session: Session, rec_id: int) -> Recomendacion:
    rec = session.get(Recomendacion, rec_id)
    if rec is None:
        raise ErrorDeDominio("recomendacion_inexistente", f"No existe la recomendación {rec_id}.",
                             {"id": rec_id}, status=404)
    return rec


def obtener(session: Session, rec_id: int) -> dict:
    return vista(session, _obtener(session, rec_id))


def listar(session: Session, estado: str | None = None) -> list[dict]:
    if estado is not None and estado not in ESTADOS:
        raise ErrorDeDominio("estado_invalido", f"Estado inválido: {estado}.",
                             {"validos": list(ESTADOS)})
    q = select(Recomendacion).order_by(Recomendacion.id.desc())
    if estado:
        q = q.where(Recomendacion.estado == estado)
    return [vista(session, r) for r in session.scalars(q).all()]


def _validar_cambios(tipo: str, cambios: dict | None) -> dict:
    if not cambios:
        raise ErrorDeDominio("cambios_requeridos", "Editar exige indicar los cambios.")
    clave = "cantidad" if tipo == "compra" else "precio"
    if clave not in cambios:
        raise ErrorDeDominio("cambios_invalidos", f"Para {tipo} los cambios deben incluir '{clave}'.")
    try:
        valor = Decimal(str(cambios[clave]))
    except InvalidOperation:
        raise ErrorDeDominio("cambios_invalidos", f"'{clave}' no es un número.") from None
    if valor < 0:
        raise ErrorDeDominio("cambios_invalidos", f"'{clave}' no puede ser negativo.")
    return {**cambios, clave: str(valor)}


def decidir(
    session: Session, rec_id: int, accion: str, cambios: dict | None, quien: str | None,
) -> dict:
    """Registra la decisión humana y la audita. No ejecuta compras ni cambia precios."""
    rec = _obtener(session, rec_id)
    if rec.estado != "propuesta":
        raise ErrorDeDominio("ya_decidida", f"La recomendación ya está {rec.estado}.",
                             {"estado": rec.estado}, status=409)
    nuevo = {"aprobar": "aprobada", "editar": "editada", "rechazar": "rechazada"}[accion]
    cambios_ok = _validar_cambios(rec.tipo, cambios) if accion == "editar" else None
    quien = (quien or "admin").strip()[:60] or "admin"
    rec.estado = nuevo
    rec.decidida_en = datetime.now(UTC)
    rec.decidida_por = quien
    rec.cambios = cambios_ok
    _auditar(session, rec, accion, quien, cambios_ok)
    session.flush()
    return vista(session, rec)
