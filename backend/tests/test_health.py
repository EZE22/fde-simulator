"""Tests for the health check."""

from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_ok() -> None:
    """The hosting platform uses this response to decide if the app is up."""
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
