"""HTTP 402 payment gate for the metered audit endpoints.

Modes (THEMIS_PAYMENTS_MODE):
- disabled: metered endpoints are unavailable. This is the default.
- sandbox:  accepts test receipts. Nothing is charged and receipts say so.
- x402:     verifies and settles x402 v1 "exact" payments through a facilitator.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import httpx

from app.config import Settings
from app.storage.store import CaseStore

AUDIT_PRICING_USD: dict[str, float] = {
    "shipment_audit": 1.50,
    "claim_audit": 2.00,
}

_FACILITATOR_TIMEOUT_SECONDS = 30.0
_ADDRESS = re.compile(r"0x[0-9a-fA-F]{40}")
_UNSAFE_PAY_TO = {"0x" + "0" * 40, "0x000000000000000000000000000000000000dead"}


class PaymentRejected(Exception):
    """The caller has not paid. Respond with HTTP 402."""


class PaymentsUnavailable(Exception):
    """This server cannot take payments right now. Respond with HTTP 503."""


class SettlementUnknown(Exception):
    """The facilitator did not confirm either way, so the payment stays reserved."""


@dataclass
class Payment:
    """A payment that passed verification and is reserved for one audit."""

    payment_id: str
    workflow: str
    payer: str
    payload: dict[str, Any]
    requirements: dict[str, Any] = field(default_factory=dict)


def _decode_header(header: str | None) -> dict[str, Any]:
    if not header or not header.strip():
        raise PaymentRejected("X-PAYMENT header is required")
    try:
        payload = json.loads(base64.b64decode(header.strip(), validate=True).decode("utf-8"))
    except Exception as exc:
        raise PaymentRejected("X-PAYMENT must be base64-encoded JSON") from exc
    if not isinstance(payload, dict):
        raise PaymentRejected("X-PAYMENT payload must be a JSON object")
    return payload


def _payment_id(*parts: str) -> str:
    return hashlib.sha256("|".join(p.lower() for p in parts).encode("utf-8")).hexdigest()


class PaymentGate:
    """Authorizes and settles payment for a single metered audit."""

    def __init__(self, settings: Settings, store: CaseStore) -> None:
        self.settings = settings
        self.store = store
        self.mode = settings.themis_payments_mode

    @property
    def supported_rails(self) -> list[str]:
        if self.mode == "x402":
            return [f"{self.settings.x402_network}-usdc"]
        return ["sandbox"] if self.mode == "sandbox" else []

    def _require_available(self) -> None:
        if self.mode == "disabled":
            raise PaymentsUnavailable("Metered payments are not enabled on this server")
        if self.mode == "x402":
            pay_to = self.settings.x402_pay_to
            if (
                not self.settings.x402_facilitator_url
                or not self.settings.themis_public_base_url
                or not _ADDRESS.fullmatch(pay_to)
                or pay_to.lower() in _UNSAFE_PAY_TO
            ):
                raise PaymentsUnavailable("x402 payments are not configured correctly")

    def requirements(self, path: str, workflow: str) -> dict[str, Any]:
        """Build the x402 PaymentRequirements object for one audit."""
        price = AUDIT_PRICING_USD[workflow]
        common = {
            "resource": self.settings.themis_public_base_url.rstrip("/") + path,
            "description": f"Themis {workflow} with signed dossier",
            "mimeType": "application/json",
            "maxTimeoutSeconds": 300,
        }
        if self.mode == "sandbox":
            return {
                **common,
                "scheme": "themis-sandbox",
                "network": "sandbox",
                "maxAmountRequired": f"{price:.2f}",
                "payTo": "none",
                "asset": "none",
                "extra": {"usdAmount": price, "note": "Test mode. No money moves."},
            }
        return {
            **common,
            "scheme": "exact",
            "network": self.settings.x402_network,
            "maxAmountRequired": str(round(price * 1_000_000)),  # USDC has 6 decimals
            "payTo": self.settings.x402_pay_to,
            "asset": self.settings.x402_asset,
            "extra": {"name": "USD Coin", "version": "2"},
        }

    def challenge(self, path: str, workflow: str, error: str) -> dict[str, Any]:
        """Build the HTTP 402 response body."""
        return {
            "x402Version": 1,
            "error": error,
            "accepts": [self.requirements(path, workflow)],
        }

    async def authorize(self, header: str | None, workflow: str, path: str) -> Payment:
        """Verify a payment and reserve it so that it cannot be used twice."""
        self._require_available()
        payload = _decode_header(header)
        if self.mode == "sandbox":
            payment = self._check_sandbox(payload, workflow)
        else:
            payment = await self._verify_x402(payload, workflow, path)

        now = datetime.now(timezone.utc).isoformat()
        if not await asyncio.to_thread(
            self.store.reserve_payment, payment.payment_id, workflow, now
        ):
            raise PaymentRejected("This payment has already been used")
        return payment

    def release(self, payment: Payment) -> None:
        """Free the payment after an audit failed before anything was charged."""
        self.store.release_payment(payment.payment_id)

    async def settle(self, payment: Payment) -> dict[str, Any]:
        """Collect the payment and return its receipt."""
        transaction = ""
        if self.mode == "x402":
            try:
                body = await self._facilitator("settle", payment.payload, payment.requirements)
            except (httpx.HTTPError, ValueError) as exc:
                raise SettlementUnknown(
                    "The payment could not be confirmed. Check your wallet before paying again."
                ) from exc
            if body.get("success") is False:
                self.release(payment)
                raise PaymentRejected(f"Settlement failed: {body.get('errorReason', 'unknown')}")
            transaction = str(body.get("transaction") or "")
            if body.get("success") is not True or not transaction:
                raise SettlementUnknown(
                    "The payment could not be confirmed. Check your wallet before paying again."
                )

        await asyncio.to_thread(self.store.complete_payment, payment.payment_id, transaction)
        settled = self.mode == "x402"
        return {
            "protocol": "x402-v1",
            "success": settled,
            "settled": settled,
            "settlement_mode": self.mode,
            "network": self.settings.x402_network if settled else "sandbox",
            "transaction": transaction,
            "payer": payment.payer,
            "amount_usd": AUDIT_PRICING_USD[payment.workflow],
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }

    def _check_sandbox(self, payload: dict[str, Any], workflow: str) -> Payment:
        payer = str(payload.get("payer") or "").strip()
        reference = str(payload.get("reference") or "").strip()
        if payload.get("rail") != "sandbox" or not payer or not reference:
            raise PaymentRejected("Sandbox payments need rail='sandbox', payer and reference")
        try:
            amount = float(payload.get("amount_usd", 0))
        except (TypeError, ValueError) as exc:
            raise PaymentRejected("Invalid amount_usd") from exc
        if not amount >= AUDIT_PRICING_USD[workflow]:
            raise PaymentRejected("Insufficient payment")
        return Payment(_payment_id("sandbox", payer, reference), workflow, payer, payload)

    async def _verify_x402(self, payload: dict[str, Any], workflow: str, path: str) -> Payment:
        requirements = self.requirements(path, workflow)
        inner = payload.get("payload")
        auth = inner.get("authorization") if isinstance(inner, dict) else None
        if (
            payload.get("x402Version") != 1
            or payload.get("scheme") != "exact"
            or payload.get("network") != self.settings.x402_network
            or not isinstance(auth, dict)
        ):
            raise PaymentRejected("Unsupported payment scheme, network or version")

        payer, nonce = str(auth.get("from") or ""), str(auth.get("nonce") or "")
        if not _ADDRESS.fullmatch(payer) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", nonce):
            raise PaymentRejected("Invalid payer or nonce")
        if str(auth.get("to") or "").lower() != self.settings.x402_pay_to.lower():
            raise PaymentRejected("Payment is addressed to a different recipient")
        value = str(auth.get("value") or "")
        if not re.fullmatch(r"[0-9]{1,30}", value) or int(value) < int(
            requirements["maxAmountRequired"]
        ):
            raise PaymentRejected("Insufficient payment")

        try:
            body = await self._facilitator("verify", payload, requirements)
        except (httpx.HTTPError, ValueError) as exc:
            raise PaymentsUnavailable("The payment facilitator is unavailable") from exc
        if body.get("isValid") is not True:
            raise PaymentRejected(f"Payment invalid: {body.get('invalidReason', 'unknown')}")

        payment_id = _payment_id(self.settings.x402_network, self.settings.x402_asset, payer, nonce)
        return Payment(payment_id, workflow, payer, payload, requirements)

    async def _facilitator(
        self, action: str, payload: dict[str, Any], requirements: dict[str, Any]
    ) -> dict[str, Any]:
        headers = {}
        if self.settings.x402_facilitator_api_key:
            headers["Authorization"] = f"Bearer {self.settings.x402_facilitator_api_key}"
        async with httpx.AsyncClient(timeout=_FACILITATOR_TIMEOUT_SECONDS) as client:
            resp = await client.post(
                f"{self.settings.x402_facilitator_url.rstrip('/')}/{action}",
                headers=headers,
                json={
                    "x402Version": 1,
                    "paymentPayload": payload,
                    "paymentRequirements": requirements,
                },
            )
        resp.raise_for_status()
        body = resp.json()
        if not isinstance(body, dict):
            raise ValueError("Unexpected facilitator response")
        return body
