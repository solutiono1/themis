"""Tests for x402 (Base USDC) and Bittensor Gamma HTTP 402 metered audit endpoints."""

import base64
import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.config import settings
from app.engine.orchestrator import ThemisOrchestrator
from app.main import app
from app.pqc.service import PQCService
from app.storage.store import CaseStore


def _encode_payment(payload: dict) -> str:
    return base64.b64encode(json.dumps(payload).encode("utf-8")).decode("ascii")


def test_x402_and_gamma_metered_shipment_gate(tmp_path: Path, monkeypatch) -> None:
    """Unpaid calls return HTTP 402 x402 contract; valid Base USDC or Gamma receipts succeed."""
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
    store = CaseStore(db_path=tmp_path / "x402.db")
    orch = ThemisOrchestrator(pqc=pqc, store=store)
    monkeypatch.setattr(main_mod, "_pqc_service", pqc)
    monkeypatch.setattr(main_mod, "_case_store", store)
    monkeypatch.setattr(main_mod, "_orchestrator", orch)
    client = TestClient(app)

    pricing = client.get("/api/v1/metered/pricing")
    assert pricing.status_code == 200
    assert pricing.json()["pricing_usd"]["shipment_audit"] == 1.50

    shipment_body = {
        "supplier_name": "Nordic Maritime Components AB",
        "origin_country": "SE",
        "origin_port": "Gothenburg",
        "destination_port": "Antwerp",
        "shipment_date": "2026-12-19",
        "declared_value_usd": 18000.0,
    }

    # 1. No X-PAYMENT -> HTTP 402 with Base USDC + Bittensor Gamma accepts
    r402 = client.post("/api/v1/metered/audit/shipment", json=shipment_body)
    assert r402.status_code == 402
    assert "X-PAYMENT-REQUIRED" in r402.headers
    accepts = r402.json()["accepts"]
    assert {a["network"] for a in accepts} == {"base", "bittensor-finney"}

    # 2. Underpaid -> HTTP 402
    underpaid = _encode_payment(
        {"rail": "base-usdc", "payer": "0xabc", "reference": "0xtx1", "amount_usd": 0.25}
    )
    r_low = client.post(
        "/api/v1/metered/audit/shipment",
        json=shipment_body,
        headers={"X-PAYMENT": underpaid},
    )
    assert r_low.status_code == 402

    # 3. Valid Bittensor Gamma receipt -> HTTP 200 + PQ-signed dossier + X-PAYMENT-RESPONSE
    gamma_paid = _encode_payment(
        {
            "rail": "bittensor-gamma",
            "payer": "5FGammaAgentWallet",
            "reference": "gamma-burn-99210",
            "amount_usd": 1.50,
        }
    )
    r_ok = client.post(
        "/api/v1/metered/audit/shipment",
        json=shipment_body,
        headers={"X-PAYMENT": gamma_paid},
    )
    assert r_ok.status_code == 200
    assert "X-PAYMENT-RESPONSE" in r_ok.headers
    body = r_ok.json()
    assert body["payment_receipt"]["rail"] == "bittensor-gamma"
    assert body["dossier"]["signature"]["algorithm"] == "Ed25519+ML-DSA-65"
