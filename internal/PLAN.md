# Themis — Master Build Plan & Todo Checklist

> **Total Phases:** **5 Phases** (`Phase 0` through `Phase 4`)  
> **Submission Deadline:** Jan 12, 2027, 11:59 PM UTC+8 (Track 3: *Build with Bittensor Subnets*)  
> **Scope Alignment:** Unified **Pre-Shipment & Customs Gate** + **Cargo & Damage Claim Gate** + **7 Bittensor Subnets** (`SN34`, `SN4`, `SN64`, `SN22`, `SN13`, `SN45`, `SN114`) + **NIST PQC Hybrid Sealing** (`ML-DSA-65` + `Ed25519` + `ML-KEM-768`) + **Offline Browser Verifier (`/verify`)**.

---

## Phase 0: Research, Architecture, Docs & Scaffold *(DONE)*
- [x] Deep ecosystem & competitor audit (6 named judges, 32 gallery projects; verified zero overlap).
- [x] Lock unified product (**Themis**), 7 Bittensor subnets, and NIST PQC compliance wedge.
- [x] Create `internal/` living documentation suite (`IDEA_AND_RESEARCH.md`, `PRD.md`, `ARCHITECTURE.md`, `SECURITY.md`, `DESIGN.md`, `PLAN.md`, `AGENTS.md`, `CLAUDE.md`, `HANDOFF.md`).
- [x] Move workspace to `C:\Users\USER\themis`, set up Python 3.12 FastAPI + `pytest`, Next.js + TS + Tailwind + `@noble/post-quantum`, and verify green builds/tests.

---

## Phase 1: Core Engine, PQC Sealing & Domain Pipeline *(DONE — Dec 17)*
- [x] **1.1 PQC Hybrid Engine (`backend/app/pqc/` + Node `@noble/post-quantum` bridge):**
  - [x] Implement canonical JSON serializer + SHA-256 digest computation.
  - [x] Implement `Ed25519` + `ML-DSA-65` (FIPS 204) keypair generation, dossier signing, and verification.
  - [x] Implement `ML-KEM-768` (FIPS 203) + `HKDF-SHA256` + `AES-256-GCM` payload vault encapsulation & decryption.
  - [x] Write `pytest` tests verifying valid seals pass, 1-byte tampering fails, and vault round-trip decrypts cleanly.
- [x] **1.2 Domain Schemas & Case Storage (`backend/app/models/`, `backend/app/storage/`):**
  - [x] Define `ShipmentAuditInput` & `ClaimAuditInput`.
  - [x] Define `SubnetResult` (`subnet_id`, `mode: live|fallback`, `latency_ms`, `confidence`, `findings`, `raw_digest`, `estimated_usd_cost`) & `ThemisDossier`.
  - [x] Implement SQLite case + dossier store (`dossiers` table) + upload validation (MIME allowlist, 10 MB limit).
- [x] **1.3 Orchestrator, Adjudicator & Honest Fallback Fixtures (`backend/app/engine/`, `backend/app/subnets/`):**
  - [x] Build async `SubnetAdapter` base class with timeout circuit-breaker (`asyncio.gather(..., return_exceptions=True)`).
  - [x] Build all 7 adapter skeletons with realistic deterministic **fallback mode** (plus `SN34` & `SN64` live HTTP hooks ready for keys).
  - [x] Build deterministic + evidence-weighted Adjudication Engine (`APPROVE` / `HOLD_FOR_REVIEW` / `ESCALATE_SIU` / `REJECT` + fraud flags + cost savings vs. Web2 baseline).
  - [x] Expose REST endpoints: `/api/v1/audit/shipment`, `/api/v1/audit/claim`, `/api/v1/cases`, `/api/v1/cases/{id}`, `/api/v1/verify`, `/api/v1/demos`, `/api/v1/demos/{id}/run`.
  - [x] Write full Phase 1 `pytest` suite (`5 passed`).

---

## Phase 2: Live Bittensor Subnet API Wiring *(DONE — Dec 18)*
- [x] **4 Live `HTTP 200` Bittensor Subnets Verified End-to-End:**
  - [x] **SN28 SayGM** (`https://api.saygm.com/v1/chat/completions`, Phala Intel TDX TEE + multimodal vision, replacing retiring BitMind API)
  - [x] **SN13 Data Universe** (`https://constellation.api.cloud.macrocosmos.ai/sn13.v1.Sn13Service/OnDemandData` over HTTP/2 `h2` — zero native DLLs)
  - [x] **SN4 Targon** (`https://api.targon.com/tha/v3/orgs` + `/region` confidential compute enclave & region check)
  - [x] **SN19 Blockmachine** (`https://rpc.blockmachine.io` keyless Finney JSON-RPC `chain_getHeader` block anchor)
- [x] **2 Additional Live Adapters Ready (currently returning `HTTP 402` until optional credits added):**
  - [x] **SN22 Desearch** (`https://api.desearch.ai/web` — free $20 community credits available)
  - [x] **SN64 Chutes** (`https://llm.chutes.ai/v1/chat/completions` — `deepseek-ai/DeepSeek-V4.1-Flash-1214-TEE`)
- [x] **Deterministic Adapters + Resilience:** **SN114 SOMA/Bitts** packet compression, **SN45 AlphaRidge** corridor analyzer, `httpx.ConnectError` retry backoff, and verified PII minimization (`minimize_for_osint`).

---

## Phase 3: Next.js Workbench, Telemetry & Browser PQC Verifier
- [ ] **3.1 Command Workbench (`/`):**
  - [ ] Mode switcher: **Pre-Shipment & Customs Gate** vs **Cargo & Damage Claim Gate**.
  - [ ] 3+ one-click realistic demo scenarios (*Clean Shipment*, *Forged BoL + Shell Supplier*, *AI-Edited Hail Damage Claim*).
  - [ ] Upload zone (images/PDF/JSON) + Policy controls (*Enforce TEE*, *PQ Vault Encryption*).
  - [ ] Live 7-Subnet Pipeline Trace cards (`LIVE` vs `FALLBACK` badge, latency ms, confidence, digest hash, cost delta).
- [ ] **3.2 Forensic Dossier Page (`/cases/[id]`):**
  - [ ] Executive Verdict Banner (0–100 risk score, decision badge, cost saved vs. manual review).
  - [ ] Tabbed evidence breakdown (*Media Forensics*, *Invoice & Line-Item Audit*, *Real-World & Supplier Intel*, *PQ Cryptographic Seal*).
  - [ ] Download PQ-signed `.json` dossier (and encrypted vault bundle demo).
- [ ] **3.3 Zero-Trust Client-Side Verifier (`/verify`):**
  - [ ] Pure browser verification using `@noble/post-quantum` (`ML-DSA-65`) + WebCrypto (`Ed25519` + `SHA-256`) with zero backend dependency.
  - [ ] Interactive "Tamper Test" button so judges can flip 1 character and watch verification fail immediately.

---

## Phase 4: Hardening, Pitch, Docs & HackQuest Submission
- [ ] Run full regression suite (`pytest`, `npm run lint`, `npm run build`, end-to-end smoke checks).
- [ ] Polish public `README.md` with architecture diagram, setup instructions, GTM pitch, and live subnet docs.
- [ ] Prepare 3-minute demo video script + record walkthrough (Pre-Shipment Gate → Claim Gate → Live Subnets → Browser PQC Tamper Proof).
- [ ] Submit on HackQuest under **Build with Bittensor Subnets** before Jan 12, 2027, 11:59 PM UTC+8.
