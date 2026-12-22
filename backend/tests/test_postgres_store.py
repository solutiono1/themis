"""Run the store against a real Postgres. Needs THEMIS_TEST_DATABASE_URL, a throwaway database."""

import os
import uuid

import pytest

from app.storage.store import CaseStore

URL = os.environ.get("THEMIS_TEST_DATABASE_URL", "")
pytestmark = pytest.mark.skipif(not URL, reason="THEMIS_TEST_DATABASE_URL is not set")


@pytest.fixture
def store() -> CaseStore:
    CaseStore(database_url=URL)
    return CaseStore(database_url=URL)  # a second start must not fail on existing tables


def _dossier(case_id: str) -> dict:
    return {
        "case_id": case_id, "workflow": "shipment_audit", "title": "t", "verdict": "APPROVE",
        "risk_score": 5, "created_at": "2026-12-22", "signature": {"payload_sha256": "ab"},
    }


def test_cases_are_isolated_and_deletable(store) -> None:
    case_id, ws = f"THM-{uuid.uuid4().hex}", f"ws_{uuid.uuid4().hex}"
    store.save_case(_dossier(case_id), {"v": "1"}, workspace_id=ws)
    record = {"filename": "p.png", "sha256": "a" * 64, "dhash": ""}
    store.record_media_hashes(case_id, [record], "2026-12-22", workspace_id=ws)
    assert store.get_case(case_id, workspace_id=ws)["vault_envelope"] == {"v": "1"}
    assert store.list_cases(workspace_id=ws)[0]["has_vault_envelope"] is True
    assert len(store.find_duplicate_media("a" * 64, "", workspace_id=ws)) == 1
    assert store.get_case(case_id, workspace_id="ws_other") is None
    assert store.delete_case(case_id, workspace_id="ws_other") is False
    assert store.delete_case(case_id, workspace_id=ws) is True
    assert store.find_duplicate_media("a" * 64, "", workspace_id=ws) == []


def test_a_payment_can_only_be_used_once(store) -> None:
    payment = uuid.uuid4().hex
    assert store.reserve_payment(payment, "shipment_audit", "2026-12-22") is True
    assert store.reserve_payment(payment, "shipment_audit", "2026-12-22") is False
    store.release_payment(payment)
    assert store.reserve_payment(payment, "shipment_audit", "2026-12-22") is True
    store.complete_payment(payment, "0xabc")
    store.release_payment(payment)  # a settled payment stays used
    assert store.reserve_payment(payment, "shipment_audit", "2026-12-22") is False


def test_every_table_has_row_level_security(store) -> None:
    conn = store._connect()
    try:
        cur = conn.cursor()
        cur.execute("SELECT relname, relrowsecurity FROM pg_class WHERE relkind = 'r' "
                    "AND relnamespace = 'public'::regnamespace")
        tables = dict(cur.fetchall())
    finally:
        conn.close()
    assert {"dossiers", "media_hashes", "payment_receipts"} <= tables.keys()
    assert all(tables.values())
