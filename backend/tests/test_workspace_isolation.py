"""Tests verifying per-workspace data isolation across dossiers and media_hashes."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.config import settings
from app.engine.orchestrator import ThemisOrchestrator
from app.main import app
from app.pqc.service import PQCService
from app.storage.store import CaseStore


def test_workspace_isolation_cases_and_delete(tmp_path: Path, monkeypatch) -> None:
    """Two distinct X-Themis-Workspace callers must never see or delete each other's cases."""
    import app.main as main_mod

    for attr in (
        "saygm_api_key",
        "macrocosmos_api_key",
        "targon_api_key",
        "desearch_api_key",
        "chutes_api_key",
        "alpharidge_api_key",
        "bitts_api_key",
        "blockmachine_rpc_url",
    ):
        monkeypatch.setattr(settings, attr, "")

    pqc = PQCService(key_file=tmp_path / "keys.json")
    store = CaseStore(db_path=tmp_path / "themis_ws.db")
    orch = ThemisOrchestrator(pqc=pqc, store=store)
    monkeypatch.setattr(main_mod, "_pqc_service", pqc)
    monkeypatch.setattr(main_mod, "_case_store", store)
    monkeypatch.setattr(main_mod, "_orchestrator", orch)

    client = TestClient(app)

    ws_a = {"X-Themis-Workspace": "ws_test_alpha_isolation"}
    ws_b = {"X-Themis-Workspace": "ws_test_beta_isolation"}

    demos_res = client.get("/api/v1/demos")
    assert demos_res.status_code == 200
    demo_id = demos_res.json()["demos"][0]["id"]

    # Workspace A runs a demo audit
    res_a = client.post(f"/api/v1/demos/{demo_id}/run", headers=ws_a)
    assert res_a.status_code == 200
    case_a = res_a.json()["dossier"]["case_id"]

    # Workspace A can list and fetch its own case
    list_a = client.get("/api/v1/cases", headers=ws_a)
    assert list_a.status_code == 200
    assert any(c["case_id"] == case_a for c in list_a.json())

    get_a = client.get(f"/api/v1/cases/{case_a}", headers=ws_a)
    assert get_a.status_code == 200

    # Workspace B cannot see, fetch, or delete Workspace A's case
    list_b = client.get("/api/v1/cases", headers=ws_b)
    assert list_b.status_code == 200
    assert all(c["case_id"] != case_a for c in list_b.json())

    get_b = client.get(f"/api/v1/cases/{case_a}", headers=ws_b)
    assert get_b.status_code == 404

    del_b = client.delete(f"/api/v1/cases/{case_a}", headers=ws_b)
    assert del_b.status_code == 404

    # Workspace A can delete its own case cleanly
    del_a = client.delete(f"/api/v1/cases/{case_a}", headers=ws_a)
    assert del_a.status_code == 200
    assert del_a.json()["deleted"] is True
