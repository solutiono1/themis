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

## Phase 3: Next.js Workbench, Telemetry & Browser PQC Verifier *(DONE — Dec 20)*
- [x] **3.1 Command Workbench (`/`):**
  - [x] Mode switcher: **Pre-Shipment & Customs Gate** vs **Cargo & Damage Claim Gate**.
  - [x] 3 one-click realistic demo scenarios (*Clean Shipment*, *Forged BoL + Shell Supplier*, *AI-Edited Hail Damage Claim*).
  - [x] Upload zone (images/PDF/TXT, 10 MB limit) + Policy controls (*Enforce TEE Only*, *ML-KEM-768 Vault*).
  - [x] Live 8-Subnet Pipeline Trace cards (`LIVE` vs `FALLBACK` badge, latency ms, risk bar, digest hash, cost delta, Finney block anchor).
- [x] **3.2 Case Ledger (`/cases`) & Forensic Dossier Page (`/cases/[id]`):**
  - [x] SQLite-backed Case Ledger table with risk scores, verdicts, SHA-256 previews, and ML-KEM vault badges.
  - [x] Executive Verdict Banner + 4-tab evidence breakdown (*Subnet Trace*, *Risk Flags*, *PQC Seal & ML-KEM Vault*, *Raw JSON*) + JSON export.
- [x] **3.3 Zero-Trust Client-Side Verifier (`/verify`):**
  - [x] Pure browser verification using `@noble/post-quantum` (`ML-DSA-65`) + `@noble/curves` (`Ed25519`) + WebCrypto `SHA-256` with RFC-8785 number-normalized canonicalization.
  - [x] Interactive **Simulate 1-Field Tamper** & **Restore Original** controls + optional backend cross-check.
  - [x] Verified `npm run lint` (0 errors) and `npm run build` (all routes green).

---

## Phase 4: Hardening, Pitch, Docs & HackQuest Submission *(In Progress — Dec 20)*
- [x] Add `/api/v1/pqc/public-keys`, `:3001` CORS support, and pass full regression suite (`pytest`: **7/7 passed**, `eslint`: **0 errors**, `next build`: **passed**).
- [x] Polish public `README.md` with Mermaid architecture diagram, live 8-subnet table, NIST PQC spec, quickstart, API reference, and add MIT `LICENSE`.
- [x] Write HackQuest Short Pitch & Go-to-Market strategy (`internal/PITCH_AND_GTM.md`) and 3-minute Demo Script (`internal/DEMO_SCRIPT.md`).
- [x] **Phase 4A — Real File Forensics & Cross-Claim Duplicate Graph (`PR #5`):** `pypdf` text/producer extraction, Pillow EXIF/C2PA/AI-editor scanning, and SQLite 64-bit `dHash` perceptual duplicate fraud detection (`pytest`: **10/10 passed**).
- [x] **Phase 4B — Native `themis-mcp` Server (`PR #6`):** JSON-RPC stdio MCP server exposing `themis_audit_shipment`, `themis_audit_claim`, `themis_verify_dossier`, `themis_list_cases` (`pytest`: **11/11 passed**).
- [x] **Phase 4C — `x402` (Base USDC) + Bittensor `Gamma` Metered API (`PR #7`):** HTTP `402 Payment Required` metered audit endpoints + PQ-signed settlement receipts (`pytest`: **12/12 passed**).
- [x] **UI/UX Redesign Pass (`PR #9`):** Derived Image 7 design system via `/davinci` (`internal/themis-DESIGN.md`), generated bespoke Themis logo/favicon & burnished-bronze backdrop, built editorial Landing (`/`), Legal & Compliance suite (`/terms`, `/privacy`, `/cookies`, Cookie Consent, form consent, `DELETE /api/v1/cases/{id}`), and redesigned `/workbench`, `/cases`, `/cases/[id]`, and `/verify`.
- [x] Merge approved PRs #1–#7 into `main` on GitHub.
- [ ] Approve & merge UI Redesign PR (#9) into `main`, record 3-minute walkthrough demo video & submit on HackQuest under **Build with Bittensor Subnets** before Jan 12, 2027, 11:59 PM UTC+8.

---

## Phase 5: Security & Correctness Audit Fixes *(In Review — Dec 22)*
- [ ] Review and merge the 16 stacked `fix/01-…` to `fix/16-…` branches **in order**.
- [ ] Before deploying `fix/04`: copy the live server's `backend/.themis_keys.json` into `THEMIS_KEYS_JSON`.
- [ ] Set `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` on the backend and `NEXT_PUBLIC_THEMIS_TRUSTED_KEY_IDS` on the frontend.
- [ ] Decide what to do with rows stored before `fix/05`, which still contain private data.
- [ ] Retake the README screenshots, and update the pitch deck, `PITCH_AND_GTM.md` and `DEMO_SCRIPT.md`, which still make the old TEE, cost and Gamma claims.
