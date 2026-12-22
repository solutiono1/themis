"""Obvious shipment risks must be caught without any live subnet."""

import pytest

from app.engine.rules import normalize_domain

WS = {"X-Themis-Workspace": "ws_rules_test_workspace_1"}
BASE = {
    "supplier_name": "Nordic Valves AB",
    "supplier_domain": "nordicvalves.se",
    "origin_country": "SE",
    "origin_port": "Gothenburg",
    "destination_port": "Newark",
    "shipment_date": "2026-12-15",
    "declared_value_usd": 1000,
}


def _item(**extra) -> dict:
    return {
        "description": "Steel valves", "hs_code": "8481.80", "quantity": 1,
        "unit_price_usd": 1000, "declared_total_usd": 1000, **extra,
    }


def _audit(api, **extra) -> dict:
    resp = api.client.post("/api/v1/audit/shipment", json={**BASE, **extra}, headers=WS)
    assert resp.status_code == 200
    return resp.json()["dossier"]


@pytest.mark.parametrize(
    ("change", "flag"),
    [
        ({"origin_country": "ir"}, "Iran"),
        ({"origin_country": "Iran"}, "Iran"),
        ({"destination_port": "Bandar Abbas"}, "Iran"),
        ({"invoice_text": "Enriched uranium parts"}, "nuclear"),
        ({"line_items": [_item(description="Lithium battery pack", hs_code="9503.00")]}, "misclass"),
        ({"line_items": [_item(declared_total_usd=99999)]}, "math mismatch"),
        ({"line_items": [_item()], "declared_value_usd": 100000}, "Header total"),
    ],
)
def test_severe_risks_are_rejected(api, change, flag) -> None:
    dossier = _audit(api, **change)
    assert dossier["verdict"] == "REJECT"
    assert any(flag in f for f in dossier["flags"])


@pytest.mark.parametrize(
    "change",
    [
        {"supplier_domain": "https://pay-now.xyz/invoice"},
        {"supplier_domain": "sales@gmail.com"},
        {"line_items": [_item(hs_code="850760")]},
        {"line_items": [_item(hs_code="2844.10")]},
        {"destination_port": "Aden"},
    ],
)
def test_moderate_risks_are_scored_for_review(api, change) -> None:
    dossier = _audit(api, **change)
    assert dossier["verdict"] == "HOLD_FOR_REVIEW"
    assert dossier["risk_score"] >= 35


@pytest.mark.parametrize(
    "change",
    [
        {},
        {"line_items": [_item(description="Laptop with lithium battery pack", hs_code="8471.30")]},
        {"line_items": [_item(description="Lithium grease", hs_code="3403.19")]},
        {"origin_port": "Baden-Baden", "destination_port": "Tehrangeles"},
    ],
)
def test_ordinary_shipments_raise_no_risk(api, change) -> None:
    dossier = _audit(api, **change)
    assert dossier["local_checks"]["risk_signal"] == 0
    assert dossier["local_checks"]["flags"] == []


def test_normalize_domain() -> None:
    for raw in ("Acme.com", "https://www.acme.com/x?y", "ops@acme.com", "acme.com:443", "acme.com."):
        assert normalize_domain(raw) == "acme.com"
