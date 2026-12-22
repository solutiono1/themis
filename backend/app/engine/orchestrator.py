"""Multi-subnet async orchestrator, risk adjudicator, and PQ dossier builder."""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from app.engine.demos import SIMULATED_RESULTS
from app.engine.redaction import build_redactor
from app.engine.rules import run_local_checks
from app.forensics.analyzer import analyze_case_attachments
from app.models.schemas import (
    ClaimAuditInput,
    CostTelemetry,
    ShipmentAuditInput,
    SubnetResult,
    VerdictType,
    WorkflowType,
)
from app.pqc.canonical import canonicalize_payload, sha256_hex
from app.pqc.service import PQCService
from app.storage.store import CaseStore, validate_attachments
from app.subnets.adapters import (
    AlphaRidgeAdapter,
    BlockmachineAdapter,
    ChutesAdapter,
    DataUniverseAdapter,
    DesearchAdapter,
    SayGMAdapter,
    SomaBittsAdapter,
    TargonAdapter,
)

# Raw inputs that are only ever stored inside the encrypted vault
_VAULT_FIELDS = (
    "claimant_name",
    "policy_number",
    "invoice_text",
    "repair_invoice_text",
    "claim_narrative",
    "line_items",
)

_SUBNET_WEIGHTS: dict[str, float] = {
    "SN28": 0.24,
    "SN64": 0.22,
    "SN22": 0.16,
    "SN13": 0.12,
    "SN45": 0.10,
}


# An approval needs one of each: a review of the paperwork and something found by an outside search
_REVIEW_SUBNETS = {"SN28", "SN64"}
_SEARCH_SUBNETS = {"SN22", "SN13"}


def _missing_for_approval(results: list[SubnetResult], has_documents: bool) -> list[str]:
    """List what is still needed before a low-risk case may be approved automatically."""
    done = [r for r in results if r.mode != "fallback"]
    missing = []
    if not has_documents:
        missing.append("an invoice, line items or an uploaded file")
    if not any(r.subnet_id in _REVIEW_SUBNETS for r in done):
        missing.append("a completed document review (SN28 or SN64)")
    # A search that found nothing says nothing about the case
    if not any(
        r.subnet_id in _SEARCH_SUBNETS
        and (r.mode == "simulated" or r.findings.get("results_count", 0) > 0)
        for r in done
    ):
        missing.append("a web or social search with results (SN22 or SN13)")
    return missing


def _has_documents(context: dict[str, Any]) -> bool:
    """True if the caller supplied paperwork, not only form fields."""
    return bool(
        any(str(context.get(k) or "").strip() for k in ("invoice_text", "repair_invoice_text"))
        or context.get("line_items")
        or any(a.get("content_b64") or a.get("text_content") for a in context["attachments"])
    )


def compute_verdict(
    workflow: WorkflowType,
    results: list[SubnetResult],
    local_risk: float = 0.0,
    forensics_risk: float = 0.0,
    local_flags: list[str] | None = None,
    has_documents: bool = True,
) -> tuple[int, VerdictType, list[str]]:
    """Combine subnet, local and file findings into a 0-100 score and verdict.

    Checks that did not run are left out. They do not count as low risk.
    """
    flags = list(local_flags or [])
    for res in results:
        flags.extend(res.flags)

    scored = [r for r in results if r.mode != "fallback" and r.subnet_id in _SUBNET_WEIGHTS]
    total_weight = sum(_SUBNET_WEIGHTS[r.subnet_id] for r in scored)
    average = (
        sum(r.risk_signal * _SUBNET_WEIGHTS[r.subnet_id] for r in scored) / total_weight
        if scored
        else 0.0
    )

    # One strong finding must not be averaged away
    strongest = max([local_risk, forensics_risk, *(r.risk_signal for r in scored)])
    if strongest >= 0.85:
        floor = strongest * 0.78
    elif max(local_risk, forensics_risk) >= 0.35:
        floor = max(0.35, max(local_risk, forensics_risk) * 0.6)
    else:
        floor = 0.0
    if forensics_risk >= 0.90:
        floor = max(floor, forensics_risk * 0.90)
    risk_score = max(0, min(100, round(max(average, floor) * 100)))

    if workflow == "shipment_audit":
        if risk_score >= 70:
            verdict: VerdictType = "REJECT"
        elif risk_score >= 35:
            verdict = "HOLD_FOR_REVIEW"
        else:
            verdict = "APPROVE"
    else:
        if risk_score >= 60:
            verdict = "ESCALATE_SIU"
        elif risk_score >= 35:
            verdict = "HOLD_FOR_REVIEW"
        else:
            verdict = "APPROVE"

    if verdict == "APPROVE" and (missing := _missing_for_approval(results, has_documents)):
        verdict = "HOLD_FOR_REVIEW"
        flags.append(f"Cannot be auto-approved. Still needed: {'; '.join(missing)}")

    return risk_score, verdict, flags


def _simulate(result: SubnetResult, demo_id: str) -> SubnetResult:
    """Swap a subnet that did not run live for its scripted demo result, if it has one."""
    scripted = SIMULATED_RESULTS.get(demo_id, {}).get(result.subnet_id)
    if result.mode == "live" or scripted is None:
        return result
    findings = {"simulated": True}
    return result.model_copy(
        update={
            "mode": "simulated",
            "status": "ok",
            "confidence": 1.0,
            "risk_signal": scripted["risk_signal"],
            "summary": f"Simulated for this demo: {scripted['summary']}",
            "flags": [f"[Simulated] {flag}" for flag in scripted.get("flags", [])],
            "findings": findings,
            "raw_digest": sha256_hex(canonicalize_payload(findings)),
        }
    )


class ThemisOrchestrator:
    """Coordinates SN114 pre-compression, 7-subnet parallel fan-out, and PQ sealing."""

    def __init__(
        self,
        pqc: PQCService | None = None,
        store: CaseStore | None = None,
    ) -> None:
        self.pqc = pqc or PQCService()
        self.store = store or CaseStore()
        self.compressor = SomaBittsAdapter()
        self.fanout_adapters = [
            SayGMAdapter(),
            TargonAdapter(),
            ChutesAdapter(),
            DesearchAdapter(),
            DataUniverseAdapter(),
            BlockmachineAdapter(),
            AlphaRidgeAdapter(),
        ]

    async def run_shipment_audit(
        self,
        payload: ShipmentAuditInput,
        workspace_id: str = "default",
        demo_id: str | None = None,
    ) -> dict[str, Any]:
        """Execute Workflow 1 (Pre-Shipment & Customs Gate) and persist PQ-sealed dossier."""
        validated_atts = await asyncio.to_thread(validate_attachments, payload.attachments)
        ctx = payload.model_copy(update={"attachments": validated_atts}).model_dump()
        ctx["workflow"] = "shipment_audit"
        title = f"{payload.supplier_name} ({payload.origin_port} -> {payload.destination_port})"
        exposure_usd = payload.declared_value_usd
        return await self._execute_pipeline(
            workflow="shipment_audit",
            title=title,
            exposure_usd=exposure_usd,
            context=ctx,
            encrypt_vault=payload.encrypt_vault,
            workspace_id=workspace_id,
            demo_id=demo_id,
        )

    async def run_claim_audit(
        self,
        payload: ClaimAuditInput,
        workspace_id: str = "default",
        demo_id: str | None = None,
    ) -> dict[str, Any]:
        """Execute Workflow 2 (Cargo & Damage Claim Gate) and persist PQ-sealed dossier."""
        validated_atts = await asyncio.to_thread(validate_attachments, payload.attachments)
        ctx = payload.model_copy(update={"attachments": validated_atts}).model_dump()
        ctx["workflow"] = "claim_audit"
        title = f"Cargo claim at {payload.incident_location} ({payload.incident_date})"
        exposure_usd = payload.claimed_amount_usd
        return await self._execute_pipeline(
            workflow="claim_audit",
            title=title,
            exposure_usd=exposure_usd,
            context=ctx,
            encrypt_vault=payload.encrypt_vault,
            workspace_id=workspace_id,
            demo_id=demo_id,
        )

    async def run_demo(
        self, scenario: dict[str, Any], workspace_id: str = "default"
    ) -> dict[str, Any]:
        """Run a built-in scenario. Its dossier is permanently marked as a demo."""
        if scenario["workflow"] == "shipment_audit":
            return await self.run_shipment_audit(
                ShipmentAuditInput(**scenario["payload"]), workspace_id, demo_id=scenario["id"]
            )
        return await self.run_claim_audit(
            ClaimAuditInput(**scenario["payload"]), workspace_id, demo_id=scenario["id"]
        )

    async def _execute_pipeline(
        self,
        workflow: WorkflowType,
        title: str,
        exposure_usd: float,
        context: dict[str, Any],
        encrypt_vault: bool,
        workspace_id: str = "default",
        demo_id: str | None = None,
    ) -> dict[str, Any]:
        started = time.perf_counter()

        # Step 0: Deterministic local artifact forensics (PDF extraction, EXIF/C2PA, dHash duplicate graph)
        forensics = await asyncio.to_thread(
            analyze_case_attachments,
            context.get("attachments", []),
            find_duplicates_fn=lambda sha256, dhash: self.store.find_duplicate_media(
                sha256=sha256, dhash=dhash, workspace_id=workspace_id
            ),
        )
        if forensics["extracted_pdf_text"]:
            target_field = "invoice_text" if workflow == "shipment_audit" else "repair_invoice_text"
            existing = str(context.get(target_field) or "")
            context[target_field] = (existing + "\n\n" + forensics["extracted_pdf_text"]).strip()

        # Step 1: SN114 Context Compression before the parallel subnet calls
        comp_result = await self.compressor.run(context)

        # Step 2: Parallel fan-out across 7 subnets with exception isolation
        raw_results = await asyncio.gather(
            *(adapter.run(context) for adapter in self.fanout_adapters),
            return_exceptions=True,
        )
        results: list[SubnetResult] = [comp_result]
        for adapter, item in zip(self.fanout_adapters, raw_results):
            if isinstance(item, SubnetResult):
                results.append(item)
            else:
                skipped = adapter.not_run_result()
                results.append(
                    SubnetResult(
                        subnet_id=adapter.subnet_id,
                        subnet_name=adapter.subnet_name,
                        role=adapter.role,
                        mode="fallback",
                        status="degraded",
                        latency_ms=1,
                        raw_digest=sha256_hex(canonicalize_payload(skipped["findings"])),
                        estimated_usd_cost=0.0,
                        web2_baseline_usd_cost=0.0,
                        **skipped,
                    )
                )

        local = run_local_checks(context)

        if demo_id:
            title = f"[DEMO] {title}"
            results = [_simulate(result, demo_id) for result in results]

        risk_score, verdict, flags = compute_verdict(
            workflow,
            results,
            local_risk=float(local["risk_signal"]),
            forensics_risk=float(forensics["risk_signal"]),
            local_flags=[*local["flags"], *forensics["flags"]],
            has_documents=_has_documents(context),
        )
        total_latency_ms = max(1, int((time.perf_counter() - started) * 1000))

        themis_usd = round(sum(r.estimated_usd_cost for r in results), 4)
        web2_usd = round(sum(r.web2_baseline_usd_cost for r in results), 2)
        savings_usd = round(max(0.0, web2_usd - themis_usd), 2)
        savings_pct = round((savings_usd / web2_usd) * 100, 1) if web2_usd > 0 else 0.0
        live_count = sum(1 for r in results if r.mode == "live")
        simulated_count = sum(1 for r in results if r.mode == "simulated")

        anchor = next((r.findings for r in results if r.subnet_id == "SN19"), {})
        case_id = f"THM-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:12].upper()}"
        created_at = datetime.now(timezone.utc).isoformat()

        telemetry = CostTelemetry(
            themis_subnet_usd=themis_usd,
            web2_baseline_usd=web2_usd,
            savings_usd=savings_usd,
            savings_pct=savings_pct,
            total_latency_ms=total_latency_ms,
            live_subnets_count=live_count,
            fallback_subnets_count=len(results) - live_count - simulated_count,
            simulated_subnets_count=simulated_count,
        )

        vault_envelope: dict[str, str] | None = None
        if encrypt_vault:
            sensitive_blob = json.dumps(
                {
                    "case_id": case_id,
                    "raw_context": {
                        k: v
                        for k, v in context.items()
                        if k in _VAULT_FIELDS
                    },
                },
                sort_keys=True,
            ).encode("utf-8")
            vault_envelope = await asyncio.to_thread(
                self.pqc.seal_vault_payload, sensitive_blob, aad=case_id.encode("utf-8")
            )

        redact = build_redactor(
            [str(context.get("claimant_name", "")), str(context.get("policy_number", ""))]
        )
        trace = []
        for result in results:
            entry = result.model_dump()
            for key in ("summary", "flags", "findings"):
                entry[key] = redact(entry[key])
            if entry["findings"] != result.findings:
                entry["raw_digest"] = sha256_hex(canonicalize_payload(entry["findings"]))
            trace.append(entry)

        unsigned_dossier: dict[str, Any] = {
            "schema_version": "themis.dossier.v1",
            "case_id": case_id,
            "case_ref": redact(context.get("case_ref") or case_id),
            "workflow": workflow,
            "is_demo": demo_id is not None,
            "title": redact(title),
            "created_at": created_at,
            "exposure_usd": exposure_usd,
            "risk_score": risk_score,
            "verdict": verdict,
            "fraud_prevented_usd": exposure_usd if verdict in {"REJECT", "ESCALATE_SIU"} else 0.0,
            "flags": redact(flags),
            "telemetry": telemetry.model_dump(),
            "bittensor_anchor": {
                "subnet": "SN19 Blockmachine",
                "block_number": anchor.get("block_number"),
                "state_root": anchor.get("state_root"),
                "parent_hash": anchor.get("parent_hash"),
            },
            "subnet_trace": trace,
            "local_checks": redact(local),
            "artifact_forensics": redact(
                {
                    "files_inspected": forensics["files_inspected"],
                    "duplicate_matches": forensics["duplicate_matches"],
                    "file_reports": forensics["file_reports"],
                }
            ),
            "privacy_controls": {
                "tee_attestation_verified": False,
                "osint_pii_minimized": True,
                "vault_encrypted": vault_envelope is not None,
                "vault_kem": vault_envelope["kem_algorithm"] if vault_envelope else None,
            },
        }

        signed_dossier = await asyncio.to_thread(self.pqc.sign_dossier, unsigned_dossier)
        await asyncio.to_thread(
            self.store.save_case,
            signed_dossier,
            vault_envelope=vault_envelope,
            workspace_id=workspace_id,
        )
        await asyncio.to_thread(
            self.store.record_media_hashes,
            case_id=case_id,
            media_records=forensics["media_to_record"],
            created_at=created_at,
            workspace_id=workspace_id,
        )

        return {
            "dossier": signed_dossier,
            "vault_envelope": vault_envelope,
        }
