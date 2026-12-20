"""x402 (Base USDC) and Bittensor Gamma ($1 service-credit) HTTP 402 payment contract."""

from __future__ import annotations

import base64
import json
from datetime import datetime, timezone
from typing import Any

BASE_USDC_ASSET = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
DEFAULT_PAY_TO = "0x000000000000000000000000000000000000dEaD"

AUDIT_PRICING_USD: dict[str, float] = {
    "shipment_audit": 1.50,
    "claim_audit": 2.00,
}


def build_402_payload(resource: str, workflow: str, pay_to: str = DEFAULT_PAY_TO) -> dict[str, Any]:
    """Construct an x402 v1 Payment Required payload supporting Base USDC and Bittensor Gamma."""
    price_usd = AUDIT_PRICING_USD.get(workflow, 1.50)
    usdc_atomic = str(int(round(price_usd * 1_000_000)))  # 6 decimals for USDC
    return {
        "x402Version": 1,
        "error": "X-PAYMENT header required for metered enterprise audit",
        "accepts": [
            {
                "scheme": "exact",
                "network": "base",
                "maxAmountRequired": usdc_atomic,
                "resource": resource,
                "description": f"Themis 8-subnet {workflow} + NIST ML-DSA-65/ML-KEM-768 dossier",
                "mimeType": "application/json",
                "payTo": pay_to,
                "maxTimeoutSeconds": 300,
                "asset": BASE_USDC_ASSET,
                "extra": {"name": "USD Coin", "version": "2", "usdAmount": price_usd},
            },
            {
                "scheme": "gamma-credit",
                "network": "bittensor-finney",
                "maxAmountRequired": f"{price_usd:.2f}",
                "resource": resource,
                "description": "Bittensor Gamma ($1 non-transferable service credits)",
                "mimeType": "application/json",
                "payTo": "themis.gamma.treasury",
                "maxTimeoutSeconds": 300,
                "asset": "GAMMA",
                "extra": {"unitValueUsd": 1.0, "usdAmount": price_usd},
            },
        ],
    }


def verify_payment_header(header_val: str | None, workflow: str) -> tuple[bool, dict[str, Any] | str]:
    """Decode and validate base64 JSON X-PAYMENT receipt against required audit price."""
    if not header_val or not header_val.strip():
        return False, "Missing X-PAYMENT header"

    required_usd = AUDIT_PRICING_USD.get(workflow, 1.50)
    try:
        raw = base64.b64decode(header_val.strip(), validate=True)
        payload = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        return False, f"Malformed X-PAYMENT base64 JSON: {exc}"

    if not isinstance(payload, dict):
        return False, "X-PAYMENT payload must be a JSON object"

    rail = str(payload.get("rail") or "")
    if rail not in {"base-usdc", "bittensor-gamma"}:
        return False, "Unsupported payment rail (expected 'base-usdc' or 'bittensor-gamma')"

    payer = str(payload.get("payer") or "").strip()
    reference = str(payload.get("reference") or "").strip()
    try:
        amount_usd = float(payload.get("amount_usd", 0.0))
    except (TypeError, ValueError):
        return False, "Invalid amount_usd in X-PAYMENT header"

    if not payer or not reference:
        return False, "X-PAYMENT must include 'payer' and 'reference' (tx hash or Gamma receipt ID)"
    if amount_usd + 1e-6 < required_usd:
        return False, f"Insufficient payment: received ${amount_usd:.2f}, required ${required_usd:.2f}"

    return True, {
        "protocol": "x402-v1",
        "rail": rail,
        "payer": payer,
        "reference": reference,
        "amount_usd": round(amount_usd, 2),
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "settlement_mode": "sandbox_receipt",
    }
