"""Base Bittensor subnet adapter interface with timeout protection and PII minimization."""

from __future__ import annotations

import asyncio
import time
from abc import ABC, abstractmethod
from typing import Any

import httpx

from app.config import settings
from app.models.schemas import SubnetResult
from app.pqc.canonical import canonicalize_payload, sha256_hex


def minimize_for_osint(context: dict[str, Any]) -> dict[str, Any]:
    """Strip PII, tax IDs, bank details, and raw invoices before web and social searches."""
    if context["workflow"] == "shipment_audit":
        return {
            "workflow": "shipment_audit",
            "entity_name": context["supplier_name"],
            "entity_domain": context.get("supplier_domain", ""),
            "origin_country": context["origin_country"],
            "origin_port": context["origin_port"],
            "destination_port": context["destination_port"],
            "date": context["shipment_date"],
        }
    return {
        "workflow": "claim_audit",
        "vendor_name": context.get("vendor_name", ""),
        "location": context["incident_location"],
        "date": context["incident_date"],
        "claimed_cause": context["claimed_cause"],
    }


class SubnetAdapter(ABC):
    """Abstract base class for all Bittensor subnet adapters."""

    subnet_id: str
    subnet_name: str
    role: str
    estimated_live_usd: float = 0.01
    web2_baseline_usd: float = 1.50
    # What a timeout means for this subnet, shown to the reviewer
    timeout_hint: str = ""

    @property
    def timeout_seconds(self) -> float:
        return settings.themis_subnet_timeout_seconds

    @abstractmethod
    def has_live_key(self) -> bool:
        """Return True when an upstream API key is configured for this subnet."""

    @abstractmethod
    async def execute_live(self, context: dict[str, Any]) -> dict[str, Any]:
        """Run the live upstream API call against the Bittensor subnet."""

    def not_run_result(self) -> dict[str, Any]:
        """Describe a check that did not happen. It must never read like a finding."""
        return {
            "confidence": 0.0,
            "risk_signal": 0.0,
            "summary": f"Not run. {self.subnet_name} gave no result, so this check was not done.",
            "flags": [],
            "findings": {"performed": False},
        }

    async def run(self, context: dict[str, Any]) -> SubnetResult:
        """Execute subnet with timeout circuit-breaker and honest live/fallback reporting."""
        start = time.perf_counter()
        mode: str = "fallback"
        status: str = "skipped"
        error_note: str | None = None

        if self.has_live_key():
            for attempt in range(3):
                try:
                    raw = await asyncio.wait_for(
                        self.execute_live(context),
                        timeout=self.timeout_seconds,
                    )
                    mode = "live"
                    status = "ok"
                    error_note = None
                    break
                except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
                    if attempt < 2:
                        await asyncio.sleep(0.8 * (attempt + 1))
                        continue
                    error_note = f"Live call degraded ({type(exc).__name__}): {exc}"
                    raw = self.not_run_result()
                    mode = "fallback"
                    status = "degraded"
                except (TimeoutError, httpx.TimeoutException):
                    error_note = f"No answer within {self.timeout_seconds:g} seconds."
                    if self.timeout_hint:
                        error_note += f" {self.timeout_hint}"
                    raw = self.not_run_result()
                    raw["summary"] = f"Not completed. {error_note}"
                    status = "degraded"
                    break
                except Exception as exc:
                    error_note = f"Live call degraded ({type(exc).__name__}): {exc}"
                    raw = self.not_run_result()
                    mode = "fallback"
                    status = "degraded"
                    break
        else:
            raw = self.not_run_result()

        elapsed_ms = max(1, int((time.perf_counter() - start) * 1000))
        findings = dict(raw.get("findings", {}))
        if error_note:
            findings["fallback_reason"] = error_note

        digest = sha256_hex(canonicalize_payload(findings))
        return SubnetResult(
            subnet_id=self.subnet_id,
            subnet_name=self.subnet_name,
            role=self.role,
            mode=mode,  # type: ignore[arg-type]
            status=status,  # type: ignore[arg-type]
            latency_ms=elapsed_ms,
            confidence=float(raw.get("confidence", 0.85)),
            risk_signal=float(raw.get("risk_signal", 0.0)),
            summary=str(raw.get("summary", "")),
            flags=list(raw.get("flags", [])),
            findings=findings,
            raw_digest=digest,
            estimated_usd_cost=self.estimated_live_usd if mode == "live" else 0.0,
            web2_baseline_usd_cost=self.web2_baseline_usd if mode == "live" else 0.0,
        )
