"""Modo demo (F11): deja la base en el estado oficial de apertura y ejecuta el escenario del jurado.

- `reiniciar()`: vacía todas las tablas operativas (TRUNCATE, la única forma permitida de limpiar el
  kardex append-only) y vuelve a importar data/oficial. El primer pedido vuelve a ser el 101.
- `correr_escenario(url)`: hace lo mismo que el equipo en vivo, pero por la API pública:
  1) PROV-01 sube la carne de 48 a 56 Bs/kg; 2) entran #101, #102 y #103 casi a la vez;
  3) se pide la recomendación. Con `url` usa HTTP contra el servidor en marcha (las pantallas
  reciben eventos en vivo); sin `url` usa la app en proceso (para verificación automática).
"""

from __future__ import annotations

import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from sqlalchemy import text
from sqlalchemy.orm import Session

from cba.archivos import carpeta_oficial
from cba.importacion import importar_oficial
from cba.shared.db import get_engine

PEDIDOS_OFICIALES = [
    {
        "modalidad": "mesa",
        "mesa": 3,
        "items": [
            {"producto_id": "PROD-01", "cantidad": 6},
            {"producto_id": "PROD-04", "cantidad": 4},
        ],
    },
    {
        "modalidad": "llevar",
        "items": [
            {"producto_id": "PROD-01", "cantidad": 4},
            {"producto_id": "PROD-03", "cantidad": 4},
            {"producto_id": "PROD-05", "cantidad": 2},
        ],
    },
    {
        "modalidad": "mesa",
        "mesa": 1,
        "items": [
            {"producto_id": "PROD-03", "cantidad": 2},
            {"producto_id": "PROD-04", "cantidad": 2},
            {"producto_id": "PROD-05", "cantidad": 2},
        ],
    },
]


def reiniciar() -> str:
    """Vacía las tablas de la aplicación (menos alembic_version) y reimporta data/oficial."""
    engine = get_engine()
    sql_tablas = (
        "SELECT tablename FROM pg_tables "
        "WHERE schemaname = 'public' AND tablename <> 'alembic_version'"
    )
    with engine.begin() as cx:
        tablas = [r[0] for r in cx.execute(text(sql_tablas))]
        if tablas:
            lista = ", ".join(f'"{t}"' for t in tablas)
            cx.execute(text(f"TRUNCATE {lista} RESTART IDENTITY CASCADE"))
    with Session(engine) as session:
        resultado = importar_oficial(session, carpeta_oficial())
        session.commit()
    return f"Base reiniciada ({len(tablas)} tablas vaciadas).\n{resultado.texto()}"


@dataclass
class Informe:
    lineas: list[str] = field(default_factory=list)
    ok: bool = True

    def agregar(self, linea: str) -> None:
        self.lineas.append(linea)

    def texto(self) -> str:
        return "\n".join(self.lineas)


def _cliente(url: str | None):
    if url:
        import httpx

        return httpx.Client(base_url=url.rstrip("/"), timeout=30)
    from fastapi.testclient import TestClient

    from cba.main import app

    return TestClient(app)


def correr_escenario(url: str | None = None, desfase_s: float = 0.15) -> Informe:
    inf = Informe()
    with _cliente(url) as c:
        precio_body = {
            "proveedor_id": "PROV-01",
            "insumo_id": "INS-01",
            "precio": "56.00",
            "unidad_precio": "Bs/kg",
        }
        r = c.post("/api/precios", json=precio_body)
        inf.agregar(f"1) Carne 48 → 56 Bs/kg: HTTP {r.status_code}")
        inf.ok &= r.status_code in (200, 201)
        margenes = {f["producto_id"]: f["margen"] for f in c.get("/api/costos").json()}
        resumen_m = ", ".join(f"{k} {v} %" for k, v in sorted(margenes.items()))
        inf.agregar(f"   Márgenes: {resumen_m}")

        def enviar(i_pedido: tuple[int, dict]) -> dict:
            i, cuerpo = i_pedido
            time.sleep(i * desfase_s)  # casi a la vez, conservando el orden #101, #102, #103
            resp = c.post(
                "/api/pedidos",
                json=cuerpo,
                headers={"Idempotency-Key": f"demo-{uuid.uuid4()}"},
            )
            es_json = resp.headers.get("content-type", "").startswith("application/json")
            return {"status": resp.status_code, **(resp.json() if es_json else {})}

        with ThreadPoolExecutor(max_workers=3) as ex:
            pedidos = list(ex.map(enviar, enumerate(PEDIDOS_OFICIALES)))
        for p in pedidos:
            inf.ok &= p["status"] in (200, 201)
            inf.agregar(
                f"2) Pedido #{p.get('id')} {p.get('modalidad')}: "
                f"total {p.get('total')} Bs, envases {p.get('envases')} (HTTP {p['status']})"
            )

        saldos = {s["insumo_id"]: s for s in c.get("/api/inventario/saldos").json()}
        for ins in ("INS-01", "INS-11", "INS-13"):
            s = saldos.get(ins, {})
            inf.agregar(
                f"3) {ins} {s.get('nombre', '')}: "
                f"{s.get('cantidad')} {s.get('unidad', '')} (mín {s.get('minimo')})"
            )
        resp_alertas = c.get("/api/alertas", params={"abiertas": "true"}).json()
        alertas = sorted(a["insumo_id"] for a in resp_alertas)
        inf.agregar(f"4) Alertas abiertas: {', '.join(alertas) or 'ninguna'}")
        inf.ok &= alertas == ["INS-01", "INS-11"]
        for area in ("cocina", "barra"):
            n = len(c.get("/api/comandas", params={"area": area}).json())
            inf.agregar(f"5) Comandas en {area}: {n}")

        r = c.post("/api/ia/recomendar", json={"motivo": "cambio_precio"})
        if r.status_code in (200, 201):
            rec = r.json()
            regla_cant = rec.get("regla", {}).get("cantidad")
            ia_cant = rec.get("ia", {}).get("cantidad")
            fuente = rec.get("explicacion_fuente")
            inf.agregar(
                f"6) Recomendación #{rec.get('id')} ({rec.get('estado')}): "
                f"regla {regla_cant} vs IA {ia_cant} — explicación: {fuente}"
            )
        else:
            inf.ok = False
            inf.agregar(f"6) Recomendación: HTTP {r.status_code}")
    estado_final = "OK, escenario oficial completo" if inf.ok else "REVISAR, algo no coincide"
    inf.agregar(f"RESULTADO: {estado_final}")
    return inf
