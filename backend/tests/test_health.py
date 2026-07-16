"""Smoke test for the health endpoint.

Requires a reachable database (init_db runs on startup). Run against the
docker-compose Postgres instance: `docker compose up -d db` first.
"""
from fastapi.testclient import TestClient

from app.main import app


def test_health_check():
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
