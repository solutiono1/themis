"""Smoke tests for Themis backend health endpoint."""

from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint() -> None:
    """Ensure /health returns 200 and reports expected subnet configuration keys."""
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["service"] == "themis-backend"
    assert set(data["subnets_live_configured"].keys()) == {
        "SN64_chutes",
        "SN4_targon",
        "SN34_bitmind",
        "SN22_desearch",
        "SN13_data_universe",
        "SN45_alpharidge",
        "SN114_soma_bitts",
    }
