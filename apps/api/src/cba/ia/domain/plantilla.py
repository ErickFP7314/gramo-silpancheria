"""Explicación determinista (ES/EN) armada solo con los números del payload.

Es el último recurso de la cadena de proveedores y el sustituto cuando la guardia numérica
descarta el texto del LLM. Devuelve el mismo esquema que el LLM.
"""
from cba.ia.domain.llm import Explicacion, Opcion

_T = {
    "es": {
        "ia": "Compra propuesta por la IA",
        "regla": "Regla tradicional",
        "accion_ia": "Comprar {c} {u} (costo {k} Bs).",
        "accion_regla": "Comprar {c} {u} (costo {k} Bs).",
        "just_ia": "Cubre la demanda pronosticada de {h} días más el mínimo, con stock actual {s} {u}.",
        "just_regla": "Con stock {s} {u} y mínimo {m} {u}, repone hasta 2 veces el mínimo.",
        "riesgo_ia": "Depende del pronóstico sobre historia sintética; limita por vida útil.",
        "riesgo_regla": "Puede quedarse corta ante la demanda esperada.",
        "resumen_compra": "{n}: stock {s} {u}, mínimo {m} {u}. La IA propone {ci} {u} y la regla tradicional {cr} {u}.",
        "precio": "Precio de {n}: {p} Bs",
        "accion_precio": "Fijar el precio en {p} Bs.",
        "just_precio": "Margen resultante {m} %.",
        "riesgo_precio": "Un precio mayor puede reducir las ventas; no se estimó elasticidad.",
        "resumen_precio": "El costo de {n} cambió. Hay {k} opciones de precio por plato afectado.",
        "adv": "Explicación generada con plantilla (sin LLM). Es una propuesta: la aprueba una persona.",
        "adv_datos": "Datos sintéticos, no ventas reales.",
    },
    "en": {
        "ia": "AI purchase proposal",
        "regla": "Traditional rule",
        "accion_ia": "Buy {c} {u} (cost {k} Bs).",
        "accion_regla": "Buy {c} {u} (cost {k} Bs).",
        "just_ia": "Covers the forecast demand of {h} days plus the minimum, with current stock {s} {u}.",
        "just_regla": "With stock {s} {u} and minimum {m} {u}, it restocks up to 2 times the minimum.",
        "riesgo_ia": "Relies on a forecast over synthetic history; capped by shelf life.",
        "riesgo_regla": "May fall short of the expected demand.",
        "resumen_compra": "{n}: stock {s} {u}, minimum {m} {u}. The AI proposes {ci} {u} and the traditional rule {cr} {u}.",
        "precio": "Price of {n}: {p} Bs",
        "accion_precio": "Set the price at {p} Bs.",
        "just_precio": "Resulting margin {m} %.",
        "riesgo_precio": "A higher price may reduce sales; elasticity was not estimated.",
        "resumen_precio": "The cost of {n} changed. There are {k} price options per affected dish.",
        "adv": "Explanation generated from a template (no LLM). It is a proposal: a person approves it.",
        "adv_datos": "Synthetic data, not real sales.",
    },
}


def explicacion_plantilla(tipo: str, payload: dict, idioma: str) -> Explicacion:
    t = _T.get(idioma, _T["es"])
    ins, ia, regla = payload["insumo"], payload["ia"], payload["regla"]
    u = ins["unidad"]
    adv = [t["adv"], t["adv_datos"]]
    if tipo == "precio" and payload.get("precios"):
        ops = []
        for p in payload["precios"]:
            ops.append(Opcion(
                titulo=t["precio"].format(n=p["nombre"], p=p["precio"]) + f" ({p.get('etiqueta_texto', p['etiqueta'])})",
                accion=t["accion_precio"].format(p=p["precio"]),
                justificacion=t["just_precio"].format(m=p["margen"]),
                riesgo=t["riesgo_precio"],
            ))
        n_opc = len({p["producto_id"]: 1 for p in payload["precios"]})
        resumen = t["resumen_precio"].format(n=ins["nombre"], k=n_opc)
        return Explicacion(resumen=resumen, opciones=ops, recomendada=ops[-1].titulo, advertencias=adv)
    o_ia = Opcion(
        titulo=t["ia"],
        accion=t["accion_ia"].format(c=ia["cantidad"], u=u, k=ia["costo"]),
        justificacion=t["just_ia"].format(h=ia["horizonte_dias"], s=payload["stock"], u=u),
        riesgo=t["riesgo_ia"],
    )
    o_regla = Opcion(
        titulo=t["regla"],
        accion=t["accion_regla"].format(c=regla["cantidad"], u=u, k=regla["costo"]),
        justificacion=t["just_regla"].format(s=payload["stock"], m=payload["minimo"], u=u),
        riesgo=t["riesgo_regla"],
    )
    resumen = t["resumen_compra"].format(
        n=ins["nombre"], s=payload["stock"], u=u, m=payload["minimo"],
        ci=ia["cantidad"], cr=regla["cantidad"],
    )
    opciones = [o_ia, o_regla]
    for p in payload.get("precios", []):
        if p["etiqueta"] == "recupera_margen":
            opciones.append(Opcion(
                titulo=t["precio"].format(n=p["nombre"], p=p["precio"]),
                accion=t["accion_precio"].format(p=p["precio"]),
                justificacion=t["just_precio"].format(m=p["margen"]),
                riesgo=t["riesgo_precio"],
            ))
    return Explicacion(
        resumen=resumen, opciones=opciones, recomendada=o_ia.titulo, advertencias=adv
    )
