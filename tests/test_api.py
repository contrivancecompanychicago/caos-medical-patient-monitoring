import json

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

SAMPLE = {"synthetic": True, "stream_id": "SIM-1", "heart_rate_bpm": 251, "spo2_percent": 24}


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(Settings(audit_path=tmp_path / "audit.jsonl"))) as test_client:
        yield test_client


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/ready").json()["status"] == "ready"


@pytest.mark.parametrize("change", [
    {"synthetic": False}, {"stream_id": "name"}, {"heart_rate_bpm": -1},
    {"spo2_percent": 101}, {"heart_rate_bpm": "251"}, {"unexpected": "rejected"},
])
def test_validation(client, change):
    assert client.post("/api/v1/telemetry", json=SAMPLE | change).status_code == 422
    assert client.get("/api/v1/alerts/active").json()["alerts"] == []


def test_stream_audit_and_clear(client, tmp_path):
    with client.websocket_connect("/ws/telemetry") as socket:
        response = client.post("/api/v1/telemetry", json=SAMPLE)
        assert response.status_code == 201
        assert socket.receive_json() == response.json()
        assert len(client.get("/api/v1/alerts/active").json()["alerts"]) == 2
        cleared = client.post("/api/v1/telemetry", json=SAMPLE | {
            "heart_rate_bpm": 250, "spo2_percent": 25,
        })
        assert cleared.status_code == 201
        assert socket.receive_json() == cleared.json()
    assert client.get("/api/v1/alerts/active").json()["alerts"] == []
    rows = [json.loads(line) for line in (tmp_path / "audit.jsonl").read_text().splitlines()]
    assert rows == [response.json(), cleared.json()]


def test_audit_failure(tmp_path):
    path = tmp_path / "audit.jsonl"
    with TestClient(create_app(Settings(audit_path=path))) as client:
        path.unlink()
        path.mkdir()
        assert client.get("/ready").status_code == 503
        assert client.post("/api/v1/telemetry", json=SAMPLE).status_code == 503
        assert client.get("/api/v1/alerts/active").json()["alerts"] == []
