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

## Phase 1: Core Engine, PQC Sealing & Domain Pipeline *(Next)*
- [ ] **1.1 PQC Hybrid Engine (`backend/app/pqc/` + Node `@noble/post-quantum` bridge):**
  - [ ] Implement canonical JSON serializer + SHA-256 digest computation.
  - [ ] Implement `Ed25519` + `ML-DSA-65` (FIPS 204) keypair generation, dossier signing, and verification.
  - [ ] Implement `ML-KEM-768` (FIPS 203) + `HKDF-SHA256` + `AES-256-GCM` payload vault encapsulation & decryption.
  - [ ] Write `pytest` tests verifying valid seals pass, 1-byte tampering fails, and vault round-trip decrypts cleanly.
- [ ] **1.2 Domain Schemas & Case Storage (`backend/app/models/`, `backend/app/storage/`):**
  - [ ] Define `ShipmentAuditInput` (supplier, domain, origin/dest ports, invoice/BoL docs, inspection photos, policy flags) & `ClaimAuditInput` (claim ID, incident date/location, claimed cause, damage photos, repair invoice).
  - [ ] Define `SubnetResult` (`subnet_id`, `mode: live|fallback`, `latency_ms`, `confidence`, `findings`, `raw_digest`, `estimated_usd_cost`) & `ThemisDossier`.
  - [ ] Implement SQLite case + dossier store (`cases` & `dossiers` tables) + upload validation (MIME allowlist, 10 MB limit).
- [ ] **1.3 Orchestrator, Adjudicator & Honest Fallback Fixtures (`backend/app/engine/`, `backend/app/subnets/`):**
  - [ ] Build async `SubnetAdapter` base class with timeout circuit-breaker (`asyncio.gather(..., return_exceptions=True)`).
  - [ ] Build all 7 adapter skeletons with realistic deterministic **fallback mode** (for offline/no-key testing, always explicitly flagged `mode: "fallback"`):
    - `SN114` SOMA/Bitts (context compression on large docs)
    - `SN34` BitMind (image/document AI-tampering score)
    - `SN4` Targon (TEE confidential invoice/BoL parsing)
    - `SN64` Chutes (VLM damage inventory, HS code & arithmetic audit)
    - `SN22` Desearch (live web/incident/supplier corroboration)
    - `SN13` Data Universe (social/adverse-media fraud sweep)
    - `SN45` AlphaRidge (port/trade/commodity disruption signal)
  - [ ] Build deterministic + evidence-weighted Adjudication Engine (outputs `APPROVE` / `HOLD_FOR_REVIEW` / `ESCALATE_SIU` / `REJECT` + fraud flags + cost savings vs. Web2 baseline).
  - [ ] Expose REST endpoints: `POST /api/v1/audit/shipment`, `POST /api/v1/audit/claim`, `GET /api/v1/cases`, `GET /api/v1/cases/{id}`, `POST /api/v1/verify`, plus sample demo packets (`GET /api/v1/demos`).
  - [ ] Write full Phase 1 `pytest` suite covering both workflows end-to-end.

---

## Phase 2: Live Bittensor Subnet API Wiring *(Requires Subnet API Keys)*
- [ ] Verify exact live request/response schemas and wire live HTTP/SDK calls for:
  - [ ] **SN34 BitMind** (`https://api.bitmind.ai/v1/detect/...`) — free tier 100 req/mo
  - [ ] **SN64 Chutes** (`https://llm.chutes.ai/v1/chat/completions`) — VLM & structured JSON extraction
  - [ ] **SN22 Desearch** (`desearch.ai` REST API) — incident & supplier search
  - [ ] **SN4 Targon** (`targon.com` confidential compute/inference)
  - [ ] **SN13 Data Universe** (Macrocosmos Gravity API)
  - [ ] **SN45 AlphaRidge** (trade/disruption news & sentiment feed)
  - [ ] **SN114 SOMA / Bitts** (context compression endpoint)
- [ ] Run live integration smoke tests and verify PII minimization (no raw PII sent to non-TEE OSINT subnets `SN22`/`SN13`/`SN45`).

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
