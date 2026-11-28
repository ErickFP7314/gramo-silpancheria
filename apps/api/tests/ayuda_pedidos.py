"""Ayudas de prueba: sembrar desde cero, pedidos del escenario, envío en paralelo y SSE."""
import json
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

import httpx
from conftest import RAIZ_REPO, TABLAS
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from cba.main import app
from cba.shared.db import get_engine

ESCENARIO = json.loads((RAIZ_REPO / "evals" / "escenario_oficial.json").read_text("utf-8"))
ESPERADO = ESCENARIO["esperado"]
PASO_PRECIO = ESCENARIO["pasos"][0]
PEDIDOS = ESCENARIO["pasos"][1]["pedidos"]


def sembrar_desde_cero() -> None:
    """Tablas vacías + paquete oficial (como `make demo-reset`)."""
    from cba.importacion import importar_oficial

    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {TABLAS} RESTART IDENTITY CASCADE"))
    with Session(engine) as s:
        importar_oficial(s, RAIZ_REPO / "data" / "oficial")
        s.commit()


def cuerpo_api(pedido: dict) -> dict:
    """Pedido del escenario (evals) -> cuerpo de POST /pedidos."""
    llevar = pedido["modalidad"].lower() == "para llevar"
    cuerpo = {
        "modalidad": "llevar" if llevar else "mesa",
        "items": [{"producto_id": p, "cantidad": c} for p, c in pedido["items"].items()],
    }
    if not llevar:
        cuerpo["mesa"] = pedido["mesa"]
    return cuerpo


def registrar_alza(cliente: TestClient) -> httpx.Response:
    return cliente.post("/api/precios", json={
        "insumo_id": PASO_PRECIO["id_insumo"],
        "proveedor_id": PASO_PRECIO["id_proveedor"],
        "precio": PASO_PRECIO["precio_nuevo_bs_kg"],
        "unidad_precio": "Bs/kg",
    })


def postear_en_paralelo(envios: list[tuple[str, dict]]) -> dict[str, httpx.Response]:
    """POST /pedidos simultáneos: un cliente y un hilo por pedido, liberados a la vez."""
    barrera = threading.Barrier(len(envios))

    def enviar(clave: str, cuerpo: dict) -> tuple[str, httpx.Response]:
        cliente = TestClient(app)
        barrera.wait()
        return clave, cliente.post("/api/pedidos", json=cuerpo,
                                   headers={"Idempotency-Key": clave})

    with ThreadPoolExecutor(max_workers=len(envios)) as ex:
        resultados = list(ex.map(lambda e: enviar(*e), envios))
    return dict(resultados)


def correr_escenario(prefijo: str = "esc") -> dict[str, httpx.Response]:
    """Paso 1 (alza 48 -> 56) y paso 2 (PED-101..103 en paralelo). Clave = id del escenario."""
    r = registrar_alza(TestClient(app))
    assert r.status_code == 201, r.text
    respuestas = postear_en_paralelo(
        [(f"{prefijo}-{p['id']}", cuerpo_api(p)) for p in PEDIDOS]
    )
    return {clave.removeprefix(f"{prefijo}-"): r for clave, r in respuestas.items()}


# --- servidor real para SSE ----------------------------------------------------------------


@contextmanager
def servidor_real():
    """Uvicorn en un hilo, en un puerto libre (el SSE necesita un servidor de verdad)."""
    import uvicorn

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    puerto = sock.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, log_level="warning", lifespan="off"))
    hilo = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    hilo.start()
    limite = time.monotonic() + 10
    while not server.started and time.monotonic() < limite:
        time.sleep(0.02)
    try:
        yield f"http://127.0.0.1:{puerto}"
    finally:
        server.should_exit = True
        hilo.join(timeout=10)
        sock.close()


class LectorSSE:
    """Lee un flujo SSE en un hilo y junta líneas y eventos (bloques terminados en línea vacía)."""

    def __init__(self, url: str, headers: dict | None = None, max_s: float = 10):
        self.url, self.headers, self.max_s = url, headers or {}, max_s
        self.lineas: list[str] = []
        self.eventos: list[dict] = []
        self.cabeceras: httpx.Headers | None = None
        self.conectado = threading.Event()
        self._parar = threading.Event()
        self._hilo = threading.Thread(target=self._leer, daemon=True)

    def __enter__(self):
        self._hilo.start()
        assert self.conectado.wait(10), "el flujo SSE no abrió"
        return self

    def __exit__(self, *exc):
        self._parar.set()
        self._hilo.join(timeout=self.max_s + 5)

    def _leer(self) -> None:
        bloque: dict = {}
        fin = time.monotonic() + self.max_s
        try:
            with httpx.stream("GET", self.url, headers=self.headers,
                              timeout=httpx.Timeout(self.max_s)) as r:
                self.cabeceras = r.headers
                for linea in r.iter_lines():
                    self.lineas.append(linea)
                    if linea.startswith(": conectado"):
                        self.conectado.set()
                    if linea == "":
                        if "event" in bloque:
                            self.eventos.append(bloque)
                        bloque = {}
                    elif not linea.startswith(":"):
                        campo, _, valor = linea.partition(":")
                        bloque[campo] = valor.removeprefix(" ")
                    if self._parar.is_set() or time.monotonic() > fin:
                        return
        except httpx.ReadTimeout:
            return
        finally:
            self.conectado.set()

    def esperar(self, condicion, max_s: float = 8) -> bool:
        limite = time.monotonic() + max_s
        while time.monotonic() < limite:
            if condicion(self):
                return True
            time.sleep(0.05)
        return condicion(self)

    def de_tipo(self, tipo: str) -> list[dict]:
        return [json.loads(e["data"]) | {"_id": int(e["id"])}
                for e in self.eventos if e.get("event") == tipo]
