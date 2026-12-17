# Themis — Agent & Orchestrator Handoff

> **Last Updated:** 2026-12-17 02:33 UTC+1  
> **Current Phase:** Phase 1 Complete → Ready for PR Review & Phase 2 (`Live 7-Subnet API Wiring`)  
> **Workspace Path:** `C:\Users\USER\themis`  
> **Active Git Branch:** `feat/phase-1-core-engine` (branched from `main`, no remote configured yet)

---

## 1. Current Verified State
- **Git & Author Policy:** Local repo initialized (`main` at `4749ea5`), Phase 1 built on `feat/phase-1-core-engine`. All commits authored strictly as `solutiono1 <solutionkanu206128@gmail.com>`. Never push directly to `main`.
- **Phase 1 Backend Implemented & Tested (`pytest`: 5/5 passed):**
  - `backend/app/pqc/` — `canonical.py`, `pqc_bridge.mjs`, `service.py`: Canonical SHA-256 + `Ed25519` + `ML-DSA-65` (NIST FIPS 204) dossier sealing/verification + `ML-KEM-768` (NIST FIPS 203) + `AES-256-GCM` vault encryption.
  - `backend/app/models/schemas.py` — `ShipmentAuditInput`, `ClaimAuditInput`, `SubnetResult`, `CostTelemetry`, `VerifyRequest`/`VerifyResponse`, `CaseSummary`.
  - `backend/app/storage/store.py` — SQLite `dossiers` table (`backend/data/themis.db`, gitignored) + MIME allowlist & 10 MB upload guard.
  - `backend/app/subnets/` — `base.py` (`SubnetAdapter` with `asyncio.wait_for` timeout circuit-breaker & `minimize_for_osint` PII stripper) + `adapters.py` (all 7 subnets: `SN114`, `SN34`, `SN4`, `SN64`, `SN22`, `SN13`, `SN45`).
  - `backend/app/engine/` — `demos.py` (3 realistic enterprise scenarios) + `orchestrator.py` (SN114 pre-compression + parallel 6-subnet fan-out + weighted/smoking-gun adjudicator + PQ sealing).
  - `backend/app/main.py` — Full REST endpoints (`/health`, `/api/v1/demos`, `/api/v1/demos/{id}/run`, `/api/v1/audit/shipment`, `/api/v1/audit/claim`, `/api/v1/cases`, `/api/v1/cases/{id}`, `/api/v1/verify`).
- **Frontend:** Next.js 16.5.1 + TS + Tailwind + `@noble/post-quantum` v0.8.0 (`npm run build` passed in Phase 0; UI build begins in Phase 3 after Phase 2 live subnet wiring).

---

## 2. Verified Environment Notes (Do Not Rediscover)
1. **Windows Application Control Blocks:**
   - Bare `pip.exe` is blocked → ALWAYS use `python -m pip` or `.\.venv\Scripts\python.exe -m pip`.
   - `pqcrypto` native `.pyd` DLL is blocked → Removed; `@noble/post-quantum` pure JS bridge (`backend/app/pqc/pqc_bridge.mjs`) + Python `cryptography` works cleanly.
2. **Subnet Live vs Fallback Status:**
   - All 7 adapters currently run in honest `mode: "fallback"` when keys are absent.
   - `SN64` (Chutes `https://llm.chutes.ai/v1/chat/completions`) and `SN34` (BitMind `https://api.bitmind.ai/v1/detect/image`) have live HTTP adapters implemented; `SN4`, `SN22`, `SN13`, `SN45`, `SN114` have live hooks stubbed pending Phase 2 endpoint verification with real keys.

---

## 3. Exact Next Tasks (Phase 2)
1. User creates GitHub repo and adds remote (`git remote add origin <url>`), then we push `feat/phase-1-core-engine` and open PR #1 for review/merge.
2. Provision Bittensor subnet API keys in `backend/.env` (starting with BitMind free tier, Chutes, Desearch, Targon, Macrocosmos, AlphaRidge, Bitts).
3. Wire and verify live HTTP/SDK payloads for `SN4`, `SN22`, `SN13`, `SN45`, `SN114` and test live calls end-to-end.
