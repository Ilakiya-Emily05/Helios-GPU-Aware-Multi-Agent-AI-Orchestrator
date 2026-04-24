from fastapi.testclient import TestClient
from app.main import app
import sys
import os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, project_root)
client = TestClient(app)


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_text_only():
    response = client.post(
        "/api/v1/analyze",
        data={"input_text": "Suspicious activity detected"}
    )

    assert response.status_code == 200

    data = response.json()

    assert "agents" in data
    assert "vision" in data["agents"]
    assert "llm" in data["agents"]
    assert "risk" in data["agents"]


def test_risk_logic():
    response = client.post(
        "/api/v1/analyze",
        data={"input_text": "Unauthorized intrusion with weapon"}
    )

    data = response.json()

    assert data["agents"]["risk"]["risk_level"] in ["MEDIUM", "HIGH"]