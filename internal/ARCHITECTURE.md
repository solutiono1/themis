# Themis — System Architecture

> **Last Updated:** 2026-12-14  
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
|  2. Context Compactor (SN114 SOMA/Bitts adapter)                  |
|  3. Parallel Subnet Fan-Out Orchestrator (asyncio + timeouts)     |
|     ├── SN34 BitMind  (media/doc deepfake & tamper forensics)     |
|     ├── SN4  Targon   (confidential TEE compute / inference)      |
|     ├── SN64 Chutes   (VLM extraction, HS code & math audit)      |
|     ├── SN22 Desearch (live web, X & company corroboration)       |
|     ├── SN13 Data Universe (Macrocosmos Gravity social sweep)     |
|     └── SN45 AlphaRidge (trade/port/commodity disruption feed)    |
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
- `mode`: `"live"` | `"fallback"` (never falsified; surfaced directly in UI and dossier)
- `latency_ms`: integer execution duration
- `confidence`: float `[0.0, 1.0]`
- `findings`: structured dict (scores, citations, extracted fields, red flags)
- `raw_digest`: SHA-256 of raw upstream response for auditability
- `estimated_usd_cost`: cost estimate to compute savings vs. centralized baseline

### Verified Upstream Endpoints & SDKs
1. **SN64 — Chutes:** OpenAI-compatible `POST https://llm.chutes.ai/v1/chat/completions`, header `Authorization: Bearer <CHUTES_API_KEY>` (`cpk_...`).
2. **SN34 — BitMind:** `POST https://api.bitmind.ai/v1/detect/...`, header `Authorization: Bearer <BITMIND_API_KEY>` (100 free req/mo).
3. **SN22 — Desearch (Datura):** REST / SDK / MCP via `desearch.ai` console API key.
4. **SN4 — Targon:** Targon Confidential Computing / inference API via `targon.com` service key.
5. **SN13 — Data Universe (Macrocosmos):** `macrocosmos` Python SDK / Gravity API (`app.macrocosmos.ai/gravity`).
6. **SN45 — AlphaRidge:** AlphaRidge intelligence API endpoint (market/news/disruption signals).
7. **SN114 — SOMA / Bitts:** Context compression / agent layer (`bitts.io`), with deterministic local compression fallback when document length exceeds budget and remote key is absent.

*(Exact endpoint paths & request payloads for SN4, SN22, SN13, SN45, and SN114 must be verified against live docs/responses before marking each adapter `live-verified` in `HANDOFF.md`.)*

---

## 4. Resilience & Circuit-Breaking
- Each subnet call executes with an explicit async timeout (`SUBNET_TIMEOUT_SECONDS`, default `15s`) inside `asyncio.gather(..., return_exceptions=True)`.
- If one non-critical subnet times out or hits a rate limit, the orchestrator logs the degraded step, marks its status cleanly, and continues adjudication using remaining subnet signals rather than crashing the case.

---

## 5. Implemented FastAPI Endpoints (`backend/app/main.py`)
- `GET /health` — Service status + configured live-key booleans (no secrets).
- `GET /api/v1/demos` — Lists the 3 preloaded freight/customs/claim scenarios.
- `POST /api/v1/demos/{scenario_id}/run` — Executes a demo scenario end-to-end across all 7 subnets + PQC seal.
- `POST /api/v1/audit/shipment` — Workflow 1: Pre-Shipment & Customs Gate (`ShipmentAuditInput`).
- `POST /api/v1/audit/claim` — Workflow 2: Cargo & Damage Claim Gate (`ClaimAuditInput`).
- `GET /api/v1/cases` & `GET /api/v1/cases/{case_id}` — SQLite case listing & dossier/vault retrieval.
- `POST /api/v1/verify` — Verifies canonical SHA-256 + hybrid `Ed25519 + ML-DSA-65` dossier signature.
