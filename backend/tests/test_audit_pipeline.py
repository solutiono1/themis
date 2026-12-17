"""End-to-end tests for Themis Pre-Shipment Gate, Claim Gate, 7-subnet trace, and PQC verification."""

from pathlib import Path

from fastapi.testclient import TestClient

from app.engine.demos import DEMO_SCENARIOS
from app.engine.orchestrator import ThemisOrchestrator
from app.main import app
from app.pqc.service import PQCService
from app.storage.store import CaseStore


def _make_isolated_client(tmp_path: Path, monkeypatch) -> TestClient:
    """Wire isolated tmp SQLite DB + key file into app module globals for clean test runs."""
    import app.main as main_mod

    pqc = PQCService(key_file=tmp_path / "keys.json")
    store = CaseStore(db_path=tmp_path / "themis_test.db")
    orch = ThemisOrchestrator(pqc=pqc, store=store)
    monkeypatch.setattr(main_mod, "_pqc_service", pqc)
    monkeypatch.setattr(main_mod, "_case_store", store)
    monkeypatch.setattr(main_mod, "_orchestrator", orch)
    return TestClient(app)


def test_demos_and_all_7_subnets_end_to_end(tmp_path: Path, monkeypatch) -> None:
    """Run all 3 demo scenarios and verify 7-subnet trace, verdicts, storage, and PQC tamper rejection."""
    client = _make_isolated_client(tmp_path, monkeypatch)

    demos_resp = client.get("/api/v1/demos")
    assert demos_resp.status_code == 200
    assert len(demos_resp.json()["demos"]) == len(DEMO_SCENARIOS)

    for scenario in DEMO_SCENARIOS:
        run_resp = client.post(f"/api/v1/demos/{scenario['id']}/run")
        assert run_resp.status_code == 200
        body = run_resp.json()
        dossier = body["dossier"]
        vault = body["vault_envelope"]

        assert dossier["verdict"] == scenario["expected_verdict"]
        assert len(dossier["subnet_trace"]) == 7
        subnet_ids = {s["subnet_id"] for s in dossier["subnet_trace"]}
        assert subnet_ids == {"SN114", "SN34", "SN4", "SN64", "SN22", "SN13", "SN45"}
        assert all(s["mode"] == "fallback" for s in dossier["subnet_trace"])
        assert dossier["telemetry"]["web2_baseline_usd"] > dossier["telemetry"]["themis_subnet_usd"]
        assert vault is not None and vault["kem_algorithm"] == "ML-KEM-768"

        # Verify clean dossier passes
        verify_ok = client.post("/api/v1/verify", json={"dossier": dossier}).json()
        assert verify_ok["valid"] is True
        assert verify_ok["ed25519_valid"] is True
        assert verify_ok["ml_dsa_65_valid"] is True

        # Verify 1-field tamper fails
        tampered = dict(dossier)
        tampered["verdict"] = "APPROVE" if dossier["verdict"] != "APPROVE" else "REJECT"
        verify_bad = client.post("/api/v1/verify", json={"dossier": tampered}).json()
        assert verify_bad["valid"] is False

        # Verify stored case retrieval
        fetched = client.get(f"/api/v1/cases/{dossier['case_id']}")
        assert fetched.status_code == 200
        assert fetched.json()["dossier"]["case_id"] == dossier["case_id"]

    listing = client.get("/api/v1/cases")
    assert listing.status_code == 200
    assert len(listing.json()) == 3


def test_attachment_mime_validation_blocks_executables(tmp_path: Path, monkeypatch) -> None:
    """Reject dangerous or unsupported upload MIME types with HTTP 400."""
    client = _make_isolated_client(tmp_path, monkeypatch)
    resp = client.post(
        "/api/v1/audit/shipment",
        json={
            "supplier_name": "Test Supplier",
            "origin_country": "DE",
            "origin_port": "Hamburg",
            "destination_port": "Newark",
            "shipment_date": "2026-12-15",
            "declared_value_usd": 1000.0,
            "attachments": [
                {
                    "filename": "payload.exe",
                    "mime_type": "application/x-msdownload",
                    "role": "other",
                    "text_content": "malicious",
                }
            ],
        },
    )
    assert resp.status_code == 400
    assert "Unsupported MIME type" in resp.json()["detail"]
