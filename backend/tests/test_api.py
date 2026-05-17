import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_healthcheck():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_system_health():
    response = client.get("/api/system/health")
    assert response.status_code == 200
    data = response.json()
    assert "playwright_ok" in data
    assert "active_sessions" in data

def test_analyze_invalid_url():
    response = client.post("/api/analyze", json={"url": "not-a-url"})
    assert response.status_code == 422 # Validation error

def test_analyze_missing_url():
    response = client.post("/api/analyze", json={})
    assert response.status_code == 422
