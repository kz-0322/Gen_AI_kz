"""Unit tests for system health and readiness endpoints."""

from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    """Test /api/v1/health returns status healthy."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["demo_mode"] is True
    assert "timestamp" in data


def test_readiness_check(client: TestClient):
    """Test /api/v1/ready returns status ready."""
    response = client.get("/api/v1/ready")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"
    assert data["components"]["database"] == "connected"


def test_prometheus_metrics(client: TestClient):
    """Test /metrics returns Prometheus plaintext metrics."""
    # Issue a health check to increment metrics
    client.get("/api/v1/health")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
    assert "http_request_duration_seconds_avg" in response.text
