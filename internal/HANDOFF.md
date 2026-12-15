# Themis — Agent & Orchestrator Handoff

> **Last Updated:** 2026-12-15 06:22 UTC+1  
> **Current Phase:** Phase 0 Complete → Ready for Phase 1 (`Core PQC Engine, Data Models & Orchestrator`)  
> **Workspace Path:** `C:\Users\USER\themis`

---

## 1. Current Verified State
- **Directory Structure Created:**
  - `internal/` — `IDEA_AND_RESEARCH.md`, `PRD.md`, `ARCHITECTURE.md`, `SECURITY.md`, `DESIGN.md`, `PLAN.md`, `AGENTS.md`, `CLAUDE.md`, `HANDOFF.md`
  - `backend/` — FastAPI + Pydantic v2 + `httpx` + `cryptography` + `pytest` inside `backend/.venv` (Python 3.12.10)
    - `app/main.py` (`GET /health` live)
    - `tests/test_health.py` (`pytest`: **1 passed**)
  - `frontend/` — Next.js 16.5.1 + TypeScript + Tailwind CSS + ESLint + `@noble/post-quantum` v0.8.0 (`npm run build`: **passed**)
  - Root `.env.example`, `.gitignore`, `README.md`

---

## 2. Verified Environment Notes (Do Not Rediscover)
1. **Windows Application Control Blocks:**
   - Bare `pip.exe` is blocked → ALWAYS use `python -m pip` or `.\.venv\Scripts\python.exe -m pip`.
   - `pqcrypto` native `.pyd` DLL is blocked by Windows App Control → Removed from `backend/requirements.txt`.
   - Python `cryptography` (Ed25519 / AES-GCM / HKDF) + FastAPI + Pydantic work cleanly.
   - `@noble/post-quantum` (`@noble/post-quantum/ml-dsa.js`, `@noble/post-quantum/ml-kem.js`) in Node 26.13.1 works with zero native binaries and shares identical FIPS 203/204 vectors with the browser verifier.
2. **All 7 Target Bittensor Subnets:**
   - Keys currently empty in `.env` (`SN64_chutes`, `SN4_targon`, `SN34_bitmind`, `SN22_desearch`, `SN13_data_universe`, `SN45_alpharidge`, `SN114_soma_bitts`).
   - Exact REST payloads for SN4, SN22, SN13, SN45, and SN114 still need live verification against their docs/keys in Phase 2 (`SN64` OpenAI-compatible `https://llm.chutes.ai/v1` and `SN34` `https://api.bitmind.ai/v1/detect/...` base URLs are verified).

---

## 3. Exact Next Tasks (Phase 1)
1. Build shared PQC sealing bridge (`ml_dsa65` + `ml_kem768` via Node `@noble/post-quantum` + `Ed25519` + `AES-256-GCM` in `backend/app/pqc/`) and write unit tests proving sign/verify + tamper detection + vault round-trip.
2. Define Pydantic schemas (`CaseInput`, `ShipmentAuditInput`, `ClaimAuditInput`, `SubnetResult`, `ThemisDossier`) and SQLite persistence (`backend/app/storage/`).
3. Implement `SubnetAdapter` base class + all 7 subnet adapters with honest `live` vs `fallback` execution modes and realistic freight/claim demo scenarios.
4. Build `/api/v1/cases/audit` and `/api/v1/cases/{id}` endpoints + full `pytest` suite.

---

## 4. Open Items for User
- Set `C:\Users\USER\.gemini\antigravity\scratch\themis` as active workspace in the IDE.
- Provision free/starter API keys (starting with **BitMind SN34** free tier, **Desearch SN22**, **Chutes SN64**, **Targon SN4**, **Macrocosmos SN13**, **AlphaRidge SN45**, **Bitts SN114**) when ready to switch adapters from `fallback` to `live`.
