"""FastAPI entrypoint for Themis verification and PQC dossier engine."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

app = FastAPI(
    title="Themis Verification Engine",
    description="Post-Quantum Verifiable Trade, Cargo & Claim Intelligence powered by Bittensor Subnets",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, object]:
    """Return service health and configured subnet mode summary (no secrets exposed)."""
    configured_subnets = {
        "SN64_chutes": bool(settings.chutes_api_key),
        "SN4_targon": bool(settings.targon_api_key),
        "SN34_bitmind": bool(settings.bitmind_api_key),
        "SN22_desearch": bool(settings.desearch_api_key),
        "SN13_data_universe": bool(settings.macrocosmos_api_key),
        "SN45_alpharidge": bool(settings.alpharidge_api_key),
        "SN114_soma_bitts": bool(settings.bitts_api_key),
    }
    return {
        "status": "ok",
        "service": "themis-backend",
        "env": settings.themis_env,
        "subnets_live_configured": configured_subnets,
    }
