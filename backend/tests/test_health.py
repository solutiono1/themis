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
        "SN28_saygm",
        "SN13_data_universe",
        "SN4_targon",
        "SN19_blockmachine",
        "SN22_desearch",
        "SN64_chutes",
        "SN45_alpharidge",
        "SN114_soma_bitts",
    }


def test_pqc_public_keys_endpoint() -> None:
    """Ensure /api/v1/pqc/public-keys exposes public keys only (never secret/private material)."""
    client = TestClient(app)
    resp = client.get("/api/v1/pqc/public-keys")
    assert resp.status_code == 200
    body = resp.json()
    keys = body["keys"]
    assert set(keys.keys()) == {
        "ed25519_public_b64",
        "ml_dsa_65_public_b64",
        "ml_kem_768_public_b64",
    }
    assert all(isinstance(v, str) and len(v) > 20 for v in keys.values())
