<div align="center">

<img src="docs/screenshots/landing.png" width="880" alt="Themis landing page" />

# Themis

**Verify every shipment and cargo claim before money moves.**

One adjudication engine that combines local file checks with Bittensor subnets, sealed with post-quantum signatures anyone can verify offline in a browser.

[Live App](https://themis-bice.vercel.app) · [Live API Docs](https://themis-backend-production-a9c65b1c.up.railway.app/docs) · [Pitch Deck PDF](docs/Themis_Pitch_Deck.pdf) · [How it works](#how-it-works) · [Run locally](#try-it-in-two-minutes)

Built for the **2026 Bittensor Global Hackathon** (Track 3: Build with Bittensor Subnets) · MIT License

</div>

---

## The idea

Global trade compliance and marine cargo insurance bleed billions every year to the same handful of tricks: forged bills of lading, newly registered shell suppliers, hazardous HS code disguises, inflated repair invoices, and AI-edited or recycled damage photos submitted across separate policies.

Today's checks rely on slow, fragmented vendors that require uploading raw commercial invoices and policyholder PII into centralized clouds, and hand back an unsigned PDF nobody can prove was not altered later.

**Themis** runs the entire shipment lifecycle in one engine: a **Pre-Shipment & Customs Gate** before cargo moves, **Batch CSV Vessel Manifest Screening** for multi-container clearances, and a **Post-Delivery Cargo Claim Gate** before payouts settle. Web and social subnets look for public evidence in parallel, checks that did not run are shown as not run, and every verdict is sealed with hybrid classical + post-quantum signatures that a browser can check without calling the backend.

## Live workbench

Open [themis-bice.vercel.app/workbench](https://themis-bice.vercel.app/workbench) to run any built-in scenario, screen a multi-container CSV manifest, or upload your own PDF invoice, bill of lading, or cargo damage photo. No account is required to test; every browser gets its own random workspace ID. Built-in scenarios are demos: scripted results are labelled `SIMULATED` and the dossier is marked `[DEMO]`.

<div align="center">
<img src="docs/screenshots/workbench.png" width="880" alt="Themis Command Workbench showing a completed cargo claim audit" />
</div>

<p align="center"><sub>The Port of Long Beach demo scenario. This screenshot was taken before demo results were labelled and before costs were limited to calls that really ran, so scores and costs differ now.</sub></p>

## How it works

Suppose a cold-chain importer submits a $64,800 marine claim after an alleged hailstorm at the Port of Long Beach, attaching a PDF repair invoice and damage photos.

1. **Local document & media forensics:** Themis extracts PDF text and producer metadata (`pypdf`), inspects uploaded images for EXIF anomalies, editor tags, and C2PA Content Credentials aligned with EU AI Act Art. 50 (`Pillow`), and checks a 64-bit perceptual `dHash` graph in Postgres/SQLite to catch recycled or recompressed photos reused across cases in the same workspace. Local rules also check line-item arithmetic, HS codes, embargoed routes and supplier domains.
2. **What leaves the server:** Case text goes to SN28 SayGM and SN64 Chutes when their keys are set, and up to two photos go to SN28. Both providers advertise confidential computing, but Themis does **not** check their attestation, so treat them as ordinary processors. SN22 and SN13 receive company, place, date and event names only. SN4 Targon receives no case data.
3. **Parallel subnet calls:** Six subnets have live integrations: case and photo review (SN28), a second case review (SN64), web search (SN22), a search of X posts (SN13), a Targon availability check (SN4), and the current Bittensor Finney block header (SN19). SN114 and SN45 have no live integration yet and always show as not run. An audit is only approved automatically if it includes paperwork, a document review (SN28 or SN64) ran, and a web or social search (SN22 or SN13) found something. Otherwise a low-risk case is held for a person.
4. **Post-quantum sealing, vaulting, and PDF certificate:** The dossier is canonicalized (RFC-8785), hashed with SHA-256, and signed with both **Ed25519** and **NIST FIPS 204 ML-DSA-65**. Sensitive payloads (claimant, policy number, invoice and claim text, line items) are left out of the readable dossier and encrypted into a vault envelope using **NIST FIPS 203 ML-KEM-768 + AES-256-GCM**. Users can export either the raw PQ JSON dossier or a 1-page **Executive PDF Forensic Certificate** ready to attach to customs or reinsurance files.
5. **Verification in the browser:** Load the exported JSON dossier into `/verify`. The browser recomputes SHA-256 and verifies both Ed25519 and ML-DSA-65 locally with zero backend calls, then checks that the signer is one of the trusted key IDs built into the site. Mutate a single field (such as the risk score or verdict) and all three checks fail immediately.

## The case ledger & multi-device sync

Every sealed audit is stored in **Supabase Postgres** (with automatic local SQLite fallback for offline dev) alongside its canonical SHA-256 digest, ML-KEM vault envelope, and perceptual image fingerprints.

- **Instant Guest Mode:** Every browser generates a random `X-Themis-Workspace` ID. Anyone who has that ID can open the workspace, so treat it like a password.
- **Optional Supabase Auth Sync:** Customs brokers and adjusters can sign in from the app sidebar to sync their Case Ledger across devices. Account workspaces need a valid Supabase access token on every request.
- **Right to Erasure:** One-click deletion in `/cases` (or `DELETE /api/v1/cases/{case_id}`) permanently purges both the sealed dossier and its `media_hashes`.

<div align="center">
<img src="docs/screenshots/cases.png" width="880" alt="Themis PQ-Sealed Case Ledger backed by Supabase Postgres and ML-KEM-768 vault" />
</div>

<p align="center"><sub>PQ-Sealed Case Ledger at <code>/cases</code> with direct forensic dossier inspection, PDF certificate export, and permanent deletion.</sub></p>

## The name

*Themis* is the Greek titaness of divine law, order, and the balanced scales. Every customs filing and insurance claim comes down to the same question: when you weigh the invoice, the photos, the weather, and the supplier record side by side, do the scales actually balance?

## Why this needs Bittensor

Themis needs model inference, web search, social search and a public time reference in one audit.

Bittensor turns each of those capabilities into an open, competing digital commodity market. Themis calls the ones you configure in parallel. The cost and savings figures in a dossier are estimates from fixed per-call prices, counted only for calls that ran.

## Trust model

- **Data minimization for search:** `minimize_for_osint` keeps invoice text, claimant names and policy numbers out of web and social searches. SN28 and SN64 do receive the full case text.
- **Trusted signers:** a dossier only verifies if it was signed by a key on the trusted list. A valid signature from any other key is reported as an unknown signer.
- **Post-quantum retention safety:** Customs filings and marine reinsurance dossiers carry 7 to 10 year legal retention mandates. Sealing with NIST `ML-DSA-65` and encrypting vaults with `ML-KEM-768` protects archives against Harvest Now, Decrypt Later threats.
- **No silent degradation:** Every subnet adapter runs inside an explicit timeout and retry circuit-breaker. If an upstream key is unconfigured or returns HTTP 402, Themis labels that subnet `NOT RUN` or `FAILED`, gives it no score and never lets it support an approval.
- **Database isolation:** the backend turns on Row-Level Security for all of its Postgres tables at startup, with no policies, so Supabase's public API cannot read them. The backend connects as the table owner and scopes every query by `workspace_id`.

## API, MCP & x402 Documentation

Full interactive OpenAPI/Swagger documentation is hosted live at **[themis-backend-production-a9c65b1c.up.railway.app/docs](https://themis-backend-production-a9c65b1c.up.railway.app/docs)**.

### Core REST Endpoints

| Endpoint | Method | Purpose |
| :--- | :---: | :--- |
| `/health` | `GET` | Service health, active database backend (`postgres` / `sqlite`), workspace isolation, and subnet readiness |
| `/api/v1/demos` | `GET` | List built-in pre-shipment and cargo claim demo scenarios |
| `/api/v1/demos/{id}/run` | `POST` | Run a built-in scenario. The dossier is marked as a demo |
| `/api/v1/audit/shipment` | `POST` | Workflow 1: Pre-Shipment & Customs Gate + PQ seal |
| `/api/v1/audit/claim` | `POST` | Workflow 2: Cargo & Damage Claim Adjudication + PQ seal |
| `/api/v1/audit/batch-csv` | `POST` | Screen up to 100 vessel manifest CSV rows for HS, shell-domain, value, and corridor risk |
| `/api/v1/cases` | `GET` | List PQ-sealed dossiers scoped to `X-Themis-Workspace` |
| `/api/v1/cases/{case_id}` | `GET` / `DELETE` | Fetch a full forensic dossier or permanently purge dossier + `media_hashes` |
| `/api/v1/verify` | `POST` | Server-side cross-check of SHA-256 + Ed25519 + NIST ML-DSA-65 |
| `/api/v1/metered/pricing` | `GET` | Per-audit prices and whether payments are switched on |
| `/api/v1/metered/audit/{workflow}` | `POST` | Paid audit. Off by default (`503`). With `THEMIS_PAYMENTS_MODE=x402`, payment is verified and settled through an x402 facilitator before the dossier is released |

Quick live API check:

```bash
curl https://themis-backend-production-a9c65b1c.up.railway.app/health
curl https://themis-backend-production-a9c65b1c.up.railway.app/api/v1/metered/pricing
```

### Native Model Context Protocol (MCP) Server

Themis ships a native stdio JSON-RPC 2.0 MCP server exposing `themis_audit_shipment`, `themis_audit_claim`, `themis_verify_dossier`, and `themis_list_cases` so Claude Desktop, Cursor, or ERP agents can invoke audits directly:

```bash
cd backend
python -m app.mcp_server
```

## Try it in two minutes

Requires Python 3.12+ and Node.js 22+. Runs locally with zero API keys (local checks only + SQLite), or connects live to Bittensor subnets and Supabase/Neon Postgres via `backend/.env`.

### 1. Start the FastAPI backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
python -m pip install -r requirements-dev.txt
npm ci
python -m uvicorn app.main:app --host 127.0.0.1 --port 8010
```

Run the automated backend test suite:

```bash
cd backend
python -m pytest -q
```

### 2. Start the Next.js frontend

```bash
cd frontend
npm ci
# Set NEXT_PUBLIC_THEMIS_API_URL=http://127.0.0.1:8010 in frontend/.env.local
npm run dev -- --port 3001
```

Open `http://localhost:3001` (or the hosted app at [themis-bice.vercel.app](https://themis-bice.vercel.app)), click **Open Workbench**, run the **AI-Edited Hail & Water Cargo Claim** scenario, export the **1-page PDF Forensic Certificate**, then click **Verify Offline** and press **Simulate 1-Field Tamper** to watch SHA-256, Ed25519, and NIST ML-DSA-65 fail live in the browser.

## What is real and what is not

| Component | Status today |
| :--- | :--- |
| **Live Production Deployment** | **LIVE** on Vercel (`themis-bice.vercel.app`), Railway Docker (`themis-backend-production-a9c65b1c.up.railway.app`), and Supabase Postgres (`us-east-1`) |
| **SN28 SayGM** (case text + up to two photos) | **Live integration.** Needs a key. Attestation is not checked |
| **SN13 Macrocosmos Data Universe** (X posts only) | **Live integration.** Needs a key |
| **SN4 Targon** (availability check) | **Live integration.** Needs a key. No case data is sent and no enclave is verified |
| **SN19 Blockmachine** (Finney block header) | **Live integration**, no key needed. Records the current block; nothing is written on-chain |
| **SN22 Desearch** & **SN64 Chutes** | **Live integrations.** Need keys and account credits; without credits they show as `FAILED` |
| **SN114 SOMA/Bitts** & **SN45 AlphaRidge** | **Not integrated.** Always shown as `NOT RUN` |
| **PDF / EXIF / C2PA / 64-bit dHash Fraud Graph** | **Real** (`pypdf`, `Pillow`, Postgres/SQLite `media_hashes`) |
| **Hybrid PQC (`ML-DSA-65` + `Ed25519`, `ML-KEM-768` + `AES-256-GCM`)** | **Real** (`@noble/post-quantum` + `cryptography`), verified in the browser against a trusted key list |
| **Batch CSV Screening, PDF Certificate & Optional Supabase Auth** | **Real** (`POST /api/v1/audit/batch-csv`, `jspdf`, `@supabase/supabase-js`) |
| **MCP Server (`app.mcp_server`)** | **Real** stdio JSON-RPC 2.0 server |
| **HTTP 402 payments (`x402`)** | **Implemented and tested against a mock facilitator.** Not yet run with real funds. Bittensor Gamma is not supported |

## Project layout

```text
themis/
├── backend/
│   ├── Dockerfile                 # Python 3.12 + Node 22 LTS production container (Railway)
│   ├── railway.json               # Railway healthcheck & restart policy
│   ├── app/
│   │   ├── main.py                # FastAPI routes (audit, batch-csv, cases, delete, verify, x402)
│   │   ├── mcp_server.py          # Native stdio MCP server for AI agents
│   │   ├── engine/                # Orchestrator, local risk rules, demos & batch CSV screener
│   │   ├── subnets/adapters.py    # Bittensor subnet adapters
│   │   ├── forensics/analyzer.py  # pypdf, EXIF/C2PA, and 64-bit dHash fraud graph
│   │   ├── pqc/                   # RFC-8785 canonicalizer, Ed25519 + ML-DSA-65 + ML-KEM-768
│   │   ├── storage/store.py       # Dual Supabase Postgres (pg8000) + SQLite workspace store
│   │   └── payments/x402.py       # HTTP 402 (Base USDC x402) gate
│   └── tests/                     # pytest suite
├── frontend/
│   └── src/
│       ├── app/                   # Landing (/), /workbench, /cases, /cases/[id], /verify, legal
│       ├── components/            # AppShell sidebar, WorkspaceAuthControl, BatchManifestPanel, DossierViewer
│       └── lib/                   # api.ts, supabase.ts, pdfCertificate.ts, offline pqcVerify.ts
└── docs/
    ├── Themis_Pitch_Deck.pdf      # 8-slide editorial pitch deck
    └── screenshots/               # Real desktop screenshots of the live application
```

## License

MIT. See [LICENSE](LICENSE).
