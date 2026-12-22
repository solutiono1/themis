# Themis — System Architecture

> **Last Updated:** 2026-12-22  
> **Stack:** Next.js (TypeScript, App Router, Tailwind CSS) + Python 3.12 (FastAPI, Pydantic v2, httpx) + Bittensor Subnets (7) + NIST Post-Quantum Cryptography

---

## 1. High-Level Topology

```text
+-------------------------------------------------------------------+
|                   frontend/ (Next.js + TypeScript)                |
|  - Case Workbench (Pre-Shipment Audit / Cargo Claim Adjudication) |
|  - Live 7-Subnet Pipeline Trace & Cost/Latency Telemetry          |
|  - Evidence Dossier Viewer + Browser PQC Signature Verifier       |
+---------------------------------+---------------------------------+
                                  | REST / SSE (JSON + multipart)
                                  v
+-------------------------------------------------------------------+
|                   backend/ (Python 3.12 + FastAPI)                |
|  1. Ingestion & Policy Router (determines mode, PII/TEE flags)    |
|  2. Context Compactor (SN114, not integrated yet)                 |
|  3. Parallel Subnet Fan-Out Orchestrator (asyncio + timeouts)     |
|     ├── SN28 SayGM    (case and photo review by a hosted model)   |
|     ├── SN4  Targon   (availability check only, no case data)     |
|     ├── SN64 Chutes   (second case review by a hosted model)      |
|     ├── SN22 Desearch (live web, X & company corroboration)       |
|     ├── SN13 Data Universe (Macrocosmos Gravity social sweep)     |
|     └── SN45 AlphaRidge (not integrated, always "not run")        |
|  4. Adjudication & Risk Scoring Engine (deterministic + LLM fuse)  |
|  5. Post-Quantum Crypto Engine                                    |
|     ├── Payload vault encryption: ML-KEM-768 + AES-256-GCM        |
|     └── Dossier seal: SHA-256 + Ed25519 + ML-DSA-65 (FIPS 204)    |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|         Local Case Store (SQLite / JSON Dossiers for MVP)         |
+-------------------------------------------------------------------+
```

---

## 2. Repository Layout

```text
themis/
├── internal/               # Living engineering, product, security & handoff docs
├── backend/                # FastAPI orchestration, subnet adapters & PQC engine
│   ├── app/
│   │   ├── main.py         # FastAPI app, CORS, lifecycle, router mounts
│   │   ├── config.py       # Env settings (subnet keys, timeouts, PQC mode)
│   │   ├── models/         # Pydantic schemas (CaseInput, SubnetTrace, Dossier)
│   │   ├── subnets/        # 1 adapter module per Bittensor subnet + base interface
│   │   ├── pqc/            # FIPS 203 ML-KEM + FIPS 204 ML-DSA + Ed25519 hybrid
│   │   ├── engine/         # Orchestrator, risk aggregator, dossier builder
│   │   └── storage/        # Case & dossier persistence
│   ├── tests/              # Pytest unit & integration tests
│   └── requirements.txt
├── frontend/               # Next.js TypeScript UI + browser PQC verifier
├── .env.example
└── README.md
```

---

## 3. Subnet Integration Contract (`SubnetAdapter`)

Every adapter implements a uniform async interface returning a `SubnetResult`:
- `subnet_id`: e.g. `SN34`
- `subnet_name`: e.g. `BitMind`
- `mode`: `"live"` | `"fallback"` (the check did not run: no score, no cost, cannot support an approval) | `"simulated"` (scripted demo result)
- `latency_ms`: integer execution duration
- `confidence`: float `[0.0, 1.0]`
- `findings`: structured dict (scores, citations, extracted fields, red flags)
- `raw_digest`: SHA-256 of raw upstream response for auditability
- `estimated_usd_cost`: cost estimate to compute savings vs. centralized baseline

### Verified Upstream Endpoints & SDKs (Updated Dec 18, 2026)
1. **SN28 — SayGM (Phala Intel TDX TEE):** `POST https://api.saygm.com/v1/chat/completions`, Bearer auth, supports text & multimodal vision (`claude-sonnet-5`, `gpt-6-luna`). **Live verified (`HTTP 200`).** *(Replaced retiring `SN34` BitMind API, which sunsets Jan 1, 2027).*
2. **SN13 — Data Universe (Macrocosmos):** `POST https://constellation.api.cloud.macrocosmos.ai/sn13.v1.Sn13Service/OnDemandData` over HTTP/2 (`httpx` + pure-Python `h2`, avoiding native `cygrpc` DLL blocked by Windows App Control). **Live verified (`HTTP 200`).**
3. **SN4 — Targon Confidential Compute:** `GET https://api.targon.com/tha/v3/orgs` and `/tha/v3/region` (legacy `/v1` retired `410 Gone`). **Live verified (`HTTP 200`).**
4. **SN19 — Blockmachine:** Keyless `POST https://rpc.blockmachine.io` (`chain_getHeader`), anchoring every dossier to live Bittensor Finney block height & state root. **Live verified (`HTTP 200`).**
5. **SN22 — Desearch:** `GET https://api.desearch.ai/web?query=...`, `Authorization: <key>`. Auth verified (`402` until credits claimed).
6. **SN64 — Chutes:** `POST https://llm.chutes.ai/v1/chat/completions` (`deepseek-ai/DeepSeek-V4.1-Flash-1214-TEE`). Auth verified (`402` until topped up).
7. **SN114 — SOMA / Bitts & SN45 — AlphaRidge:** No live integration. Always recorded as not run.

---

## 4. Resilience & Circuit-Breaking
- Each subnet call executes with an explicit async timeout (`THEMIS_SUBNET_TIMEOUT_SECONDS`, default `25s`; `THEMIS_SN13_TIMEOUT_SECONDS`, default `18s`, for SN13) inside `asyncio.gather(..., return_exceptions=True)`.
- If one non-critical subnet times out or hits a rate limit, the orchestrator logs the degraded step, marks its status cleanly, and continues adjudication using remaining subnet signals rather than crashing the case.

---

## 5. Implemented FastAPI Endpoints (`backend/app/main.py`)
- `GET /health` — Service status + configured live-key booleans (no secrets).
- `GET /api/v1/demos` — Lists the 3 preloaded freight/customs/claim scenarios.
- `POST /api/v1/demos/{scenario_id}/run` — Executes a demo scenario end-to-end across all 7 subnets + PQC seal.
- `POST /api/v1/audit/shipment` — Workflow 1: Pre-Shipment & Customs Gate (`ShipmentAuditInput`).
- `POST /api/v1/audit/claim` — Workflow 2: Cargo & Damage Claim Gate (`ClaimAuditInput`).
- `GET /api/v1/cases` & `GET /api/v1/cases/{case_id}` — SQLite case listing & dossier/vault retrieval.
- `DELETE /api/v1/cases/{case_id}` — Deletes a dossier and its media fingerprints.
- `POST /api/v1/audit/batch-csv` — Screens up to 100 manifest rows; larger files are refused.
- `GET /api/v1/metered/pricing`, `POST /api/v1/metered/audit/{shipment|claim}` — x402 payments, off by default.
- `GET /api/v1/pqc/public-keys` — Public keys and `key_id`.
- `POST /api/v1/verify` — Verifies canonical SHA-256 + hybrid `Ed25519 + ML-DSA-65` dossier signature.

---

## 6. Local Modules Added in the December 22 Audit
- `app/auth.py` — workspace resolution (Supabase token or random guest ID).
- `app/limits.py` — body size and rate limits.
- `app/engine/rules.py` — local risk rules shared by full audits and batch CSV.
- `app/engine/redaction.py` — keeps private values out of the plaintext dossier.
- `app/subnets/osint.py` — decides whether web and social text is about the case.
- `app/pqc/canonical.py` and `frontend/src/lib/canonicalJson.ts` — must produce identical bytes; `tests/test_canonical_json.py` checks both.
