"""A check that did not run must say so, cost nothing and never support an approval."""

import json

import pytest

from app.engine.orchestrator import compute_verdict
from app.models.schemas import SubnetResult
from app.subnets import adapters

WS = {"X-Themis-Workspace": "ws_fallback_test_workspace"}
SHIPMENT = {
    "supplier_name": "Nordic Valves AB",
    "origin_country": "SE",
    "origin_port": "Gothenburg",
    "destination_port": "Newark",
    "shipment_date": "2026-12-15",
    "declared_value_usd": 1000,
}
CLAIMS = ("complete", "verified", "align", "scanned", "evaluated", "enclave", "audited", "tdx")


def _audit(api, **extra) -> dict:
    resp = api.client.post("/api/v1/audit/shipment", json={**SHIPMENT, **extra}, headers=WS)
    assert resp.status_code == 200
    return resp.json()["dossier"]


def _result(subnet_id: str, risk: float, mode: str = "live") -> SubnetResult:
    return SubnetResult(
        subnet_id=subnet_id, subnet_name="x", role="x", mode=mode, latency_ms=1, confidence=1,
        risk_signal=risk, summary="x", raw_digest="x", estimated_usd_cost=0,
        web2_baseline_usd_cost=0,
    )


def test_offline_audit_claims_nothing_and_is_held(api) -> None:
    dossier = _audit(api)
    for step in dossier["subnet_trace"]:
        assert step["mode"] == "fallback" and step["status"] == "skipped"
        assert step["summary"].startswith("Not run.")
        assert not any(word in json.dumps(step).lower() for word in CLAIMS)
    assert dossier["verdict"] == "HOLD_FOR_REVIEW"
    assert dossier["telemetry"]["themis_subnet_usd"] == 0
    assert dossier["telemetry"]["savings_usd"] == 0
    assert dossier["privacy_controls"]["tee_attestation_verified"] is False


def test_failed_live_call_is_recorded_as_degraded(api, monkeypatch) -> None:
    monkeypatch.setattr(adapters.settings, "desearch_api_key", "key")

    async def boom(self, context):
        raise RuntimeError("HTTP 402")

    monkeypatch.setattr(adapters.DesearchAdapter, "execute_live", boom)
    step = next(s for s in _audit(api)["subnet_trace"] if s["subnet_id"] == "SN22")
    assert (step["mode"], step["status"]) == ("fallback", "degraded")
    assert "402" in step["findings"]["fallback_reason"]


PAPERWORK = {
    "line_items": [
        {"description": "Valve", "quantity": 1, "unit_price_usd": 1000, "declared_total_usd": 1000}
    ]
}


@pytest.fixture
def live(monkeypatch):
    """Make chosen subnets answer with a clean result."""

    def enable(review: bool, search_results: int | None) -> None:
        async def answer(self, context):
            count = {} if self.subnet_id == "SN28" else {"results_count": search_results}
            return {"confidence": 0.9, "risk_signal": 0.1, "summary": "ok", "findings": count}

        monkeypatch.setattr(adapters.SayGMAdapter, "execute_live", answer)
        monkeypatch.setattr(adapters.DesearchAdapter, "execute_live", answer)
        monkeypatch.setattr(adapters.settings, "saygm_api_key", "k" if review else "")
        monkeypatch.setattr(
            adapters.settings, "desearch_api_key", "" if search_results is None else "k"
        )

    return enable


def test_review_plus_search_plus_paperwork_is_approved(api, live) -> None:
    live(review=True, search_results=3)
    dossier = _audit(api, **PAPERWORK)
    assert dossier["verdict"] == "APPROVE"
    assert dossier["telemetry"]["themis_subnet_usd"] == 0.022


@pytest.mark.parametrize(
    ("review", "search_results", "paperwork", "needed"),
    [
        (True, None, PAPERWORK, "web or social search"),
        (True, 0, PAPERWORK, "web or social search"),
        (False, 3, PAPERWORK, "document review"),
        (True, 3, {}, "an invoice"),
        (True, 3, {"attachments": [{"filename": "a.png", "mime_type": "image/png"}]}, "an invoice"),
    ],
)
def test_partial_evidence_is_held(api, live, review, search_results, paperwork, needed) -> None:
    live(review, search_results)
    dossier = _audit(api, **paperwork)
    assert dossier["verdict"] == "HOLD_FOR_REVIEW"
    assert dossier["risk_score"] < 35
    assert needed in dossier["flags"][-1]


@pytest.mark.parametrize("subnet_id", ["SN4", "SN19", "SN114"])
def test_infrastructure_checks_are_not_evidence(subnet_id) -> None:
    assert compute_verdict("shipment_audit", [_result(subnet_id, 0.0)])[1] == "HOLD_FOR_REVIEW"


def test_missing_checks_do_not_dilute_risk() -> None:
    alone = compute_verdict("shipment_audit", [_result("SN22", 0.8)])[0]
    with_gaps = compute_verdict(
        "shipment_audit", [_result("SN22", 0.8), _result("SN28", 0.0, "fallback")]
    )[0]
    assert alone == with_gaps == 80


def test_local_checks_still_catch_bad_arithmetic_offline(api) -> None:
    item = {"description": "Valve", "quantity": 1, "unit_price_usd": 10, "declared_total_usd": 999}
    dossier = _audit(api, line_items=[item], declared_value_usd=10)
    assert dossier["risk_score"] >= 35
    assert any("math mismatch" in f for f in dossier["flags"])
