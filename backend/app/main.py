"""FastAPI entrypoint for Themis verification and PQC dossier engine."""

from __future__ import annotations

import base64
import json
from typing import Any

from pydantic import BaseModel
from fastapi import FastAPI, Header, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.engine.batch import screen_manifest_csv
from app.engine.demos import DEMO_SCENARIOS, get_demo_scenario
from app.engine.orchestrator import ThemisOrchestrator
from app.models.schemas import (
    CaseSummary,
    ClaimAuditInput,
    ShipmentAuditInput,
    VerifyRequest,
    VerifyResponse,
)
from app.payments.x402 import AUDIT_PRICING_USD, build_402_payload, verify_payment_header
from app.pqc.service import PQCService
from app.storage.store import CaseStore, sanitize_workspace_id

app = FastAPI(
    title="Themis Verification Engine",
    description="Post-Quantum Verifiable Trade, Cargo & Claim Intelligence powered by Bittensor Subnets",
    version="0.3.0",
)

_allowed_origins = [
    origin.strip()
    for origin in settings.cors_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_pqc_service = PQCService()
_case_store = CaseStore(database_url=settings.database_url or None)
_orchestrator = ThemisOrchestrator(pqc=_pqc_service, store=_case_store)


@app.get("/health")
async def health() -> dict[str, Any]:
    """Return service health and configured subnet mode summary (no secrets exposed)."""
    configured_subnets = {
        "SN28_saygm": bool(settings.saygm_api_key),
        "SN13_data_universe": bool(settings.macrocosmos_api_key),
        "SN4_targon": bool(settings.targon_api_key),
        "SN19_blockmachine": bool(settings.blockmachine_rpc_url),
        "SN22_desearch": bool(settings.desearch_api_key),
        "SN64_chutes": bool(settings.chutes_api_key),
        "SN45_alpharidge": bool(settings.alpharidge_api_key),
        "SN114_soma_bitts": bool(settings.bitts_api_key),
    }
    return {
        "status": "ok",
        "service": "themis-backend",
        "env": settings.themis_env,
        "database": _case_store.backend_kind,
        "workspace_isolation": True,
        "subnets_live_configured": configured_subnets,
    }


@app.get("/api/v1/demos")
async def list_demos() -> dict[str, Any]:
    """Return preloaded realistic freight & claim demo scenarios."""
    return {"demos": DEMO_SCENARIOS}


@app.post("/api/v1/demos/{scenario_id}/run")
async def run_demo(
    scenario_id: str,
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> dict[str, Any]:
    """Execute one of the built-in realistic demo scenarios end-to-end."""
    ws = sanitize_workspace_id(x_themis_workspace)
    scenario = get_demo_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Demo scenario '{scenario_id}' not found")
    if scenario["workflow"] == "shipment_audit":
        return await _orchestrator.run_shipment_audit(
            ShipmentAuditInput(**scenario["payload"]), workspace_id=ws
        )
    return await _orchestrator.run_claim_audit(
        ClaimAuditInput(**scenario["payload"]), workspace_id=ws
    )


@app.post("/api/v1/audit/shipment")
async def audit_shipment(
    payload: ShipmentAuditInput,
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> dict[str, Any]:
    """Run Workflow 1: Pre-Shipment & Customs Gate across Bittensor subnets + PQC seal."""
    ws = sanitize_workspace_id(x_themis_workspace)
    try:
        return await _orchestrator.run_shipment_audit(payload, workspace_id=ws)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v1/audit/claim")
async def audit_claim(
    payload: ClaimAuditInput,
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> dict[str, Any]:
    """Run Workflow 2: Cargo & Damage Claim Adjudication across Bittensor subnets + PQC seal."""
    ws = sanitize_workspace_id(x_themis_workspace)
    try:
        return await _orchestrator.run_claim_audit(payload, workspace_id=ws)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


class BatchCsvRequest(BaseModel):
    csv_text: str


@app.post("/api/v1/audit/batch-csv")
async def audit_batch_csv(
    req: BatchCsvRequest,
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> dict[str, Any]:
    """Screen up to 100 vessel manifest rows from CSV for HS, domain, value & corridor risk."""
    _ = sanitize_workspace_id(x_themis_workspace)
    try:
        return screen_manifest_csv(req.csv_text)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/v1/cases", response_model=list[CaseSummary])
async def list_cases(
    limit: int = 50,
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> list[dict[str, Any]]:
    """Return recent PQ-sealed dossiers scoped to the caller's workspace."""
    ws = sanitize_workspace_id(x_themis_workspace)
    return _case_store.list_cases(limit=min(max(limit, 1), 200), workspace_id=ws)


@app.get("/api/v1/cases/{case_id}")
async def get_case(
    case_id: str,
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> dict[str, Any]:
    """Fetch a stored PQ-signed dossier and optional ML-KEM vault scoped to workspace."""
    ws = sanitize_workspace_id(x_themis_workspace)
    record = _case_store.get_case(case_id, workspace_id=ws)
    if not record:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found")
    return record


@app.delete("/api/v1/cases/{case_id}")
async def delete_case(
    case_id: str,
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> dict[str, Any]:
    """Permanently delete a stored case dossier and associated media fingerprints."""
    ws = sanitize_workspace_id(x_themis_workspace)
    deleted = _case_store.delete_case(case_id, workspace_id=ws)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found")
    return {"deleted": True, "case_id": case_id}


@app.post("/api/v1/verify", response_model=VerifyResponse)
async def verify_dossier(req: VerifyRequest) -> dict[str, Any]:
    """Verify SHA-256 digest and hybrid Ed25519 + NIST ML-DSA-65 dossier signature."""
    return _pqc_service.verify_dossier(req.dossier)


@app.get("/api/v1/pqc/public-keys")
async def get_pqc_public_keys() -> dict[str, Any]:
    """Expose Themis public verification (Ed25519 + ML-DSA-65) and encapsulation (ML-KEM-768) keys."""
    return {
        "signature_algorithms": ["Ed25519", "ML-DSA-65 (NIST FIPS-204)"],
        "kem_algorithm": "ML-KEM-768 (NIST FIPS-203)",
        "keys": _pqc_service.public_bundle,
    }


@app.get("/api/v1/metered/pricing")
async def metered_pricing() -> dict[str, Any]:
    """Return x402 Base USDC and Bittensor Gamma per-audit pricing schedule."""
    return {
        "protocol": "x402-v1",
        "supported_rails": ["base-usdc", "bittensor-gamma"],
        "pricing_usd": AUDIT_PRICING_USD,
        "web2_manual_review_benchmark_usd": 45.0,
    }


@app.post("/api/v1/metered/audit/shipment")
async def metered_audit_shipment(
    payload: ShipmentAuditInput,
    response: Response,
    x_payment: str | None = Header(default=None, alias="X-PAYMENT"),
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> Any:
    """Metered Pre-Shipment Gate supporting HTTP 402 (x402 Base USDC / Bittensor Gamma)."""
    ws = sanitize_workspace_id(x_themis_workspace)
    ok, receipt_or_err = verify_payment_header(x_payment, "shipment_audit")
    if not ok:
        body_402 = build_402_payload("/api/v1/metered/audit/shipment", "shipment_audit")
        body_402["error"] = receipt_or_err
        return JSONResponse(
            status_code=402,
            content=body_402,
            headers={
                "X-PAYMENT-REQUIRED": base64.b64encode(
                    json.dumps(body_402).encode("utf-8")
                ).decode("ascii")
            },
        )
    result = await _orchestrator.run_shipment_audit(payload, workspace_id=ws)
    result["payment_receipt"] = receipt_or_err
    response.headers["X-PAYMENT-RESPONSE"] = base64.b64encode(
        json.dumps(receipt_or_err).encode("utf-8")
    ).decode("ascii")
    return result


@app.post("/api/v1/metered/audit/claim")
async def metered_audit_claim(
    payload: ClaimAuditInput,
    response: Response,
    x_payment: str | None = Header(default=None, alias="X-PAYMENT"),
    x_themis_workspace: str | None = Header(default=None, alias="X-Themis-Workspace"),
) -> Any:
    """Metered Cargo Claim Gate supporting HTTP 402 (x402 Base USDC / Bittensor Gamma)."""
    ws = sanitize_workspace_id(x_themis_workspace)
    ok, receipt_or_err = verify_payment_header(x_payment, "claim_audit")
    if not ok:
        body_402 = build_402_payload("/api/v1/metered/audit/claim", "claim_audit")
        body_402["error"] = receipt_or_err
        return JSONResponse(
            status_code=402,
            content=body_402,
            headers={
                "X-PAYMENT-REQUIRED": base64.b64encode(
                    json.dumps(body_402).encode("utf-8")
                ).decode("ascii")
            },
        )
    result = await _orchestrator.run_claim_audit(payload, workspace_id=ws)
    result["payment_receipt"] = receipt_or_err
    response.headers["X-PAYMENT-RESPONSE"] = base64.b64encode(
        json.dumps(receipt_or_err).encode("utf-8")
    ).decode("ascii")
    return result
