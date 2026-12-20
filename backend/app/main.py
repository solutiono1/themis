"""FastAPI entrypoint for Themis verification and PQC dossier engine."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.engine.demos import DEMO_SCENARIOS, get_demo_scenario
from app.engine.orchestrator import ThemisOrchestrator
from app.models.schemas import (
    CaseSummary,
    ClaimAuditInput,
    ShipmentAuditInput,
    VerifyRequest,
    VerifyResponse,
)
from app.pqc.service import PQCService
from app.storage.store import CaseStore

app = FastAPI(
    title="Themis Verification Engine",
    description="Post-Quantum Verifiable Trade, Cargo & Claim Intelligence powered by Bittensor Subnets",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_pqc_service = PQCService()
_case_store = CaseStore()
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
        "subnets_live_configured": configured_subnets,
    }


@app.get("/api/v1/demos")
async def list_demos() -> dict[str, Any]:
    """Return preloaded realistic freight & claim demo scenarios."""
    return {"demos": DEMO_SCENARIOS}


@app.post("/api/v1/demos/{scenario_id}/run")
async def run_demo(scenario_id: str) -> dict[str, Any]:
    """Execute one of the built-in realistic demo scenarios end-to-end."""
    scenario = get_demo_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail=f"Demo scenario '{scenario_id}' not found")
    if scenario["workflow"] == "shipment_audit":
        return await _orchestrator.run_shipment_audit(ShipmentAuditInput(**scenario["payload"]))
    return await _orchestrator.run_claim_audit(ClaimAuditInput(**scenario["payload"]))


@app.post("/api/v1/audit/shipment")
async def audit_shipment(payload: ShipmentAuditInput) -> dict[str, Any]:
    """Run Workflow 1: Pre-Shipment & Customs Gate across Bittensor subnets + PQC seal."""
    try:
        return await _orchestrator.run_shipment_audit(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/v1/audit/claim")
async def audit_claim(payload: ClaimAuditInput) -> dict[str, Any]:
    """Run Workflow 2: Cargo & Damage Claim Adjudication across Bittensor subnets + PQC seal."""
    try:
        return await _orchestrator.run_claim_audit(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/v1/cases", response_model=list[CaseSummary])
async def list_cases(limit: int = 50) -> list[dict[str, Any]]:
    """Return recent PQ-sealed dossiers stored in SQLite."""
    return _case_store.list_cases(limit=min(max(limit, 1), 200))


@app.get("/api/v1/cases/{case_id}")
async def get_case(case_id: str) -> dict[str, Any]:
    """Fetch a stored PQ-signed dossier and optional ML-KEM encrypted vault metadata."""
    record = _case_store.get_case(case_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Case '{case_id}' not found")
    return record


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
