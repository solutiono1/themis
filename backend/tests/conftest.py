"""Shared fixtures: an API client with its own keys and database, and no live subnets."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import app.main as main_mod
from app.config import settings
from app.engine.orchestrator import ThemisOrchestrator
from app.pqc.service import PQCService
from app.storage.store import CaseStore

LIVE_SETTINGS = (
    "saygm_api_key",
    "macrocosmos_api_key",
    "targon_api_key",
    "desearch_api_key",
    "chutes_api_key",
    "alpharidge_api_key",
    "bitts_api_key",
    "blockmachine_rpc_url",
)


@pytest.fixture(autouse=True)
def no_rate_limits(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tests share one client address, so only the limit tests set real limits."""
    for attr in (
        "themis_requests_per_minute",
        "themis_audits_per_minute",
        "themis_total_audits_per_hour",
    ):
        monkeypatch.setattr(settings, attr, 1_000_000)


@pytest.fixture
def api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Return an isolated client plus the store and signing service behind it."""
    for attr in LIVE_SETTINGS:
        monkeypatch.setattr(settings, attr, "")
    pqc = PQCService(key_file=tmp_path / "keys.json")
    store = CaseStore(db_path=tmp_path / "themis.db")
    orchestrator = ThemisOrchestrator(pqc=pqc, store=store)
    monkeypatch.setattr(main_mod, "_pqc_service", pqc)
    monkeypatch.setattr(main_mod, "_case_store", store)
    monkeypatch.setattr(main_mod, "_orchestrator", orchestrator)
    return SimpleNamespace(
        client=TestClient(main_mod.app), store=store, pqc=pqc, orchestrator=orchestrator
    )
