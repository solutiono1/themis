# Themis — Agent & Orchestrator Handoff

> **Last Updated:** 2026-12-18 23:49 UTC+1  
> **Current Phase:** Phase 2 Complete → Ready for PR #1 & #2 Review and Phase 3 (`Next.js Workbench & Browser PQC Verifier`)  
> **Workspace Path:** `C:\Users\USER\themis`  
> **Active Git Branch:** `feat/phase-2-live-subnets` (branched from `feat/phase-1-core-engine`)

---

## 1. Current Verified State
- **Git & PR Status:**
  - `main` (`4749ea5`) — Phase 0 baseline
  - PR #1 (`feat/phase-1-core-engine` → `main`) — Open, awaiting user merge approval
  - PR #2 (`feat/phase-2-live-subnets` → `feat/phase-1-core-engine`) — Phase 2 live subnet integrations
- **Backend Tests (`pytest`: 6/6 passed):**
  - `tests/test_health.py`, `tests/test_pqc.py`, `tests/test_audit_pipeline.py` (includes PII minimization check + all 8 subnet trace verification).
- **Live End-to-End Smoke Test Verified:**
  - **4 Subnets Live (`HTTP 200`):** `SN28 SayGM` (Phala TEE + vision), `SN13 Data Universe` (HTTP/2 X stream), `SN4 Targon` (`/tha/v3/orgs` + `/region`), `SN19 Blockmachine` (keyless Finney block anchor, e.g. `#9,752,764`).
  - **2 Subnets Ready (need optional credits):** `SN22 Desearch` (`HTTP 402`, free $20 community credits available), `SN64 Chutes` (`HTTP 402`).
  - **2 Deterministic Subnets:** `SN114 SOMA/Bitts` compressor, `SN45 AlphaRidge` corridor feed.
  - **PQC Verification:** `Ed25519` + `ML-DSA-65` + `SHA-256` verified `True` on live-assembled dossier.

---

## 2. Verified Environment & API Quirks (Do Not Rediscover)
1. **Windows Application Control Blocks:**
   - Bare `pip.exe` blocked → use `.\.venv\Scripts\python.exe -m pip`.
   - Native `.pyd` DLLs (`pqcrypto`, `grpcio` `cygrpc`) blocked → use `@noble/post-quantum` (Node bridge) and `httpx` + `h2` (pure-Python HTTP/2 for `SN13` Constellation API).
2. **Subnet API Changes Verified Dec 18, 2026:**
   - `BitMind` retired public detection API (closes Jan 1, 2027) → replaced with `SN28 SayGM` (`claude-sonnet-5` vision + `gpt-6-luna` text) + `SN19 Blockmachine`.
   - `Targon` retired `/v1` (`410 Gone`) → active base URL is `https://api.targon.com/tha/v3`.
   - `api.saygm.com` uses a short-TTL CNAME to Phala Cloud (`_.dstack-pha1-prod9.phala.network`), so `SubnetAdapter.run()` retries `httpx.ConnectError` up to 2 times with backoff, and `max_tokens=900` prevents JSON truncation.

---

## 3. Exact Next Tasks (Phase 3 — Frontend UI & Browser PQC Verifier)
1. Get user approval to merge PR #1 and PR #2 into `main`, then branch `feat/phase-3-frontend-ui`.
2. Design and build carefully with user oversight (no sloppy UI):
   - `/` — Command Workbench (Pre-Shipment Gate vs Claim Gate, 3 one-click demos, file upload, live 8-subnet trace cards showing `LIVE` vs `FALLBACK`, latency, cost delta, and Finney block anchor).
   - `/cases/[id]` — Forensic Dossier viewer + JSON download + ML-KEM vault badge.
   - `/verify` — Pure client-side zero-trust verifier (`@noble/post-quantum` ML-DSA-65 + WebCrypto SHA-256 + Ed25519) with interactive tamper test.
3. *(Optional for user before demo)*: Claim Desearch's free $20 "Support in Public" credits in `console.desearch.ai` so `SN22` flips from `402` fallback to `5th live HTTP 200` subnet.
