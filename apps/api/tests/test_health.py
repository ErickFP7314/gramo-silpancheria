"""Requiere Postgres real (`make up`). Si el puerto 5432 está ocupado:
CBA_DB_PORT=5433 make up y export DATABASE_URL=postgresql+psycopg://cba:cba_local@127.0.0.1:5433/cba
"""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from cba.main import app


def test_health_con_base_viva():
    r = TestClient(app).get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "db": "ok"}


def test_health_503_si_la_base_no_responde(monkeypatch):
    malo = create_engine(
        "postgresql+psycopg://cba:x@127.0.0.1:1/cba", connect_args={"connect_timeout": 1}
    )
    monkeypatch.setattr("cba.main.get_engine", lambda: malo)
    r = TestClient(app).get("/health")
    assert r.status_code == 503
    assert r.json()["status"] == "error"
    assert r.json()["db"].startswith("error")
