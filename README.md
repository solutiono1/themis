<div align="center">

<img src="docs/screenshots/landing.png" width="880" alt="Themis landing page" />

# Themis

**Verify every shipment and cargo claim before money moves.**

One privacy-preserving adjudication engine across eight Bittensor subnets, sealed with post-quantum signatures anyone can verify offline in a browser.

_Eight subnets. One sealed verdict._

[Live App](https://themis-bice.vercel.app) · [Live API Docs](https://themis-backend-production-a9c65b1c.up.railway.app/docs) · [Pitch Deck PDF](docs/Themis_Pitch_Deck.pdf) · [How it works](#how-it-works) · [Run locally](#try-it-in-two-minutes)

Built for the **2026 Bittensor Global Hackathon** (Track 3: Build with Bittensor Subnets) · MIT License

</div>

---

## The idea

Global trade compliance and marine cargo insurance bleed billions every year to the same handful of tricks: forged bills of lading, newly registered shell suppliers, hazardous HS code disguises, inflated repair invoices, and AI-edited or recycled damage photos submitted across separate policies.

Today's checks rely on slow, fragmented Web2 vendors that cost $14+ per audit, require uploading raw commercial invoices and policyholder PII into centralized clouds, and hand back an unsigned PDF nobody can prove was not altered later.

**Themis** runs the entire shipment lifecycle in one engine: a **Pre-Shipment & Customs Gate** before cargo moves, **Batch CSV Vessel Manifest Screening** for multi-container clearances, and a **Post-Delivery Cargo Claim Gate** before payouts settle. Sensitive documents stay inside hardware-attested Trusted Execution Environments (TEEs), public OSINT subnets corroborate real-world events in parallel, and every verdict is sealed with hybrid classical + post-quantum signatures verifiable 100% offline.

## Live workbench

Open [themis-bice.vercel.app/workbench](https://themis-bice.vercel.app/workbench) to run any built-in scenario, screen a multi-container CSV manifest, or upload your own PDF invoice, bill of lading, or cargo damage photo. No account is required to test; every browser automatically receives an isolated private workspace backed by Supabase Postgres.

<div align="center">
<img src="docs/screenshots/workbench.png" width="880" alt="Themis Command Workbench showing a completed 8-subnet cargo claim audit with live SN28 SayGM Phala TDX TEE flags and Bittensor Finney block anchor" />
</div>

<p align="center"><sub>A live run of the Port of Long Beach cargo claim scenario: 71/100 composite risk, ESCALATE TO SIU, 4/8 live subnets, Finney block anchor #9,765,884, and $0.058 compute cost vs $14.25 Web2 baseline.</sub></p>

## How it works

Suppose a cold-chain importer submits a $64,800 marine claim after an alleged hailstorm at the Port of Long Beach, attaching a PDF repair invoice and damage photos.

1. **Local document & media forensics:** Themis extracts PDF text and producer metadata (`pypdf`), inspects uploaded images for EXIF anomalies, editor tags, and C2PA Content Credentials aligned with EU AI Act Art. 50 (`Pillow`), and checks a 64-bit perceptual `dHash` graph in Postgres/SQLite to catch recycled or recompressed photos reused across separate cases.
2. **TEE privacy boundary:** Raw invoices, policy numbers, and photos route strictly to hardware enclaves (SN28 SayGM on Phala Intel TDX, SN4 Targon, and SN64 Chutes). Non-TEE OSINT subnets receive stripped entity, port, and date queries only.
3. **Parallel 8-subnet corroboration:** Eight Bittensor subnets run concurrently inside isolated async circuit-breakers: context compression (SN114), multimodal TEE forensics (SN28), enclave verification (SN4), line-item and HS-code arithmetic (SN64), live web corroboration (SN22), HTTP/2 X and Reddit adverse-media stream (SN13), keyless Bittensor Finney block header anchoring (SN19), and trade corridor disruption signals (SN45).
4. **Post-quantum sealing, vaulting, and PDF certificate:** The dossier is canonicalized (RFC-8785), hashed with SHA-256, and signed with both **Ed25519** and **NIST FIPS 204 ML-DSA-65**. Sensitive payloads are encrypted into a vault envelope using **NIST FIPS 203 ML-KEM-768 + AES-256-GCM**. Users can export either the raw PQ JSON dossier or a 1-page **Executive PDF Forensic Certificate** ready to attach to customs or reinsurance files.
5. **Zero-trust offline verification:** Load the exported JSON dossier into `/verify`. The browser recomputes SHA-256 and verifies both Ed25519 and ML-DSA-65 locally with zero backend calls. Mutate a single field (such as the risk score or verdict) and all three checks fail immediately.

## The case ledger & multi-device sync

Every sealed audit is stored in **Supabase Postgres** (with automatic local SQLite fallback for offline dev) alongside its canonical SHA-256 digest, ML-KEM vault envelope, and perceptual image fingerprints.

- **Instant Guest Mode:** Every browser generates a private `X-Themis-Workspace` ID so two users testing the live site never see or mix each other's cases.
- **Optional Supabase Auth Sync:** Customs brokers and adjusters can sign in from the app sidebar to sync their private Case Ledger across laptop and mobile.
- **Right to Erasure:** One-click deletion in `/cases` (or `DELETE /api/v1/cases/{case_id}`) permanently purges both the sealed dossier and its `media_hashes`.

<div align="center">
<img src="docs/screenshots/cases.png" width="880" alt="Themis PQ-Sealed Case Ledger backed by Supabase Postgres and ML-KEM-768 vault" />
</div>

<p align="center"><sub>PQ-Sealed Case Ledger at <code>/cases</code> with direct forensic dossier inspection, PDF certificate export, and permanent deletion.</sub></p>

## The name

*Themis* is the Greek titaness of divine law, order, and the balanced scales. Every customs filing and insurance claim comes down to the same question: when you weigh the invoice, the photos, the weather, and the supplier record side by side, do the scales actually balance?

## Why this needs Bittensor

No single Web2 cloud gives you Intel TDX confidential vision, decentralized real-time social streams, live web corroboration, on-chain block anchoring, and competitive inference for roughly six cents per audit.

Bittensor turns each of those capabilities into an open, competing digital commodity market. Themis orchestrates eight of them in parallel (~$0.058 per audit vs ~$14.25 across legacy Web2 compliance and OSINT APIs). Take Bittensor out, and you are back to slow, opaque, single-vendor silos.

## Trust model

- **Strict PII minimization:** `minimize_for_osint` strips raw invoice text, claimant names, and policy numbers before any non-TEE OSINT subnet is queried.
- **Post-quantum retention safety:** Customs filings and marine reinsurance dossiers carry 7 to 10 year legal retention mandates. Sealing with NIST `ML-DSA-65` and encrypting vaults with `ML-KEM-768` protects archives against Harvest Now, Decrypt Later threats.
- **No silent degradation:** Every subnet adapter runs inside an explicit timeout and retry circuit-breaker. If an upstream key is unconfigured or returns HTTP 402, Themis labels that subnet `FALLBACK` transparently and never fakes a `LIVE` status.
- **Database isolation:** Supabase Row-Level Security (RLS) is enabled on `dossiers` and `media_hashes`, and every API query is scoped strictly by `workspace_id`.

## API, MCP & x402 Documentation

Full interactive OpenAPI/Swagger documentation is hosted live at **[themis-backend-production-a9c65b1c.up.railway.app/docs](https://themis-backend-production-a9c65b1c.up.railway.app/docs)**.

### Core REST Endpoints

| Endpoint | Method | Purpose |
| :--- | :---: | :--- |
| `/health` | `GET` | Service health, active database backend (`postgres` / `sqlite`), workspace isolation, and subnet readiness |
| `/api/v1/demos` | `GET` | List built-in pre-shipment and cargo claim demo scenarios |
| `/api/v1/demos/{id}/run` | `POST` | Run a built-in scenario end to end across all 8 subnets |
| `/api/v1/audit/shipment` | `POST` | Workflow 1: Pre-Shipment & Customs Gate + PQ seal |
| `/api/v1/audit/claim` | `POST` | Workflow 2: Cargo & Damage Claim Adjudication + PQ seal |
| `/api/v1/audit/batch-csv` | `POST` | Screen up to 100 vessel manifest CSV rows for HS, shell-domain, value, and corridor risk |
| `/api/v1/cases` | `GET` | List PQ-sealed dossiers scoped to `X-Themis-Workspace` |
| `/api/v1/cases/{case_id}` | `GET` / `DELETE` | Fetch a full forensic dossier or permanently purge dossier + `media_hashes` |
| `/api/v1/verify` | `POST` | Server-side cross-check of SHA-256 + Ed25519 + NIST ML-DSA-65 |
| `/api/v1/metered/pricing` | `GET` | Retrieve HTTP 402 (`x402` Base USDC + Bittensor Gamma) per-audit pricing |
| `/api/v1/metered/audit/{workflow}` | `POST` | Metered M2M audit endpoint returning `402 Payment Required` challenge or signed dossier + receipt |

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

Requires Python 3.11+ and Node.js 20+. Runs locally with zero API keys (deterministic fallback mode + local SQLite), or connects live to Bittensor subnets and Supabase/Neon Postgres via `backend/.env`.

### 1. Start the FastAPI backend

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
python -m pip install -r requirements.txt
npm install
python -m uvicorn app.main:app --host 127.0.0.1 --port 8010
```

Run the automated backend test suite (14 tests covering PQC signing/tamper detection, PDF/EXIF/dHash forensics, MCP, x402, workspace isolation, and batch CSV screening):

```bash
cd backend
python -m pytest -q
```

### 2. Start the Next.js frontend

```bash
cd frontend
npm install
# Set NEXT_PUBLIC_THEMIS_API_URL=http://127.0.0.1:8010 in frontend/.env.local
npm run dev -- --port 3001
```

Open `http://localhost:3001` (or the hosted app at [themis-bice.vercel.app](https://themis-bice.vercel.app)), click **Open Workbench**, run the **AI-Edited Hail & Water Cargo Claim** scenario, export the **1-page PDF Forensic Certificate**, then click **Verify Offline** and press **Simulate 1-Field Tamper** to watch SHA-256, Ed25519, and NIST ML-DSA-65 fail live in the browser.

## What is real and what is not

| Component | Status today |
| :--- | :--- |
| **Live Production Deployment** | **LIVE** on Vercel (`themis-bice.vercel.app`), Railway Docker (`themis-backend-production-a9c65b1c.up.railway.app`), and Supabase Postgres (`us-east-1`, RLS enabled) |
| **SN28 SayGM** (Phala Intel TDX TEE + multimodal vision) | **LIVE (`HTTP 200`)** in production |
| **SN13 Macrocosmos Data Universe** (pure-Python HTTP/2 `h2`) | **LIVE (`HTTP 200`)** in production |
| **SN4 Targon** (`/tha/v3/orgs` + `/region` enclave check) | **LIVE (`HTTP 200`)** in production |
| **SN19 Blockmachine** (keyless Finney JSON-RPC block anchor) | **LIVE (`HTTP 200`)** with zero API keys required |
| **SN22 Desearch** & **SN64 Chutes** | **Live-wired**, awaiting optional account credits (`HTTP 402` falls back cleanly) |
| **SN114 SOMA/Bitts** & **SN45 AlphaRidge** | **Deterministic local adapters** with circuit-breaker parity |
| **PDF / EXIF / C2PA / 64-bit dHash Fraud Graph** | **Real** (`pypdf`, `Pillow`, Postgres/SQLite `media_hashes`) |
| **Hybrid PQC (`ML-DSA-65` + `Ed25519`, `ML-KEM-768` + `AES-256-GCM`)** | **Real** (`@noble/post-quantum` + `cryptography`), verified offline in browser |
| **Batch CSV Screening, PDF Certificate & Optional Supabase Auth** | **Real** (`POST /api/v1/audit/batch-csv`, `jspdf`, `@supabase/supabase-js`) |
| **MCP Server (`app.mcp_server`) & HTTP 402 (`x402` + Gamma)** | **Real** stdio JSON-RPC 2.0 server and metered REST gate |

## Project layout

```text
themis/
├── backend/
│   ├── Dockerfile                 # Python 3.12 + Node 20 LTS production container (Railway)
│   ├── railway.json               # Railway healthcheck & restart policy
│   ├── app/
│   │   ├── main.py                # FastAPI routes (audit, batch-csv, cases, delete, verify, x402)
│   │   ├── mcp_server.py          # Native stdio MCP server for AI agents
│   │   ├── engine/                # Async 8-subnet orchestrator & batch CSV manifest screener
│   │   ├── subnets/adapters.py    # 8 Bittensor subnet adapters + PII minimization
│   │   ├── forensics/analyzer.py  # pypdf, EXIF/C2PA, and 64-bit dHash fraud graph
│   │   ├── pqc/                   # RFC-8785 canonicalizer, Ed25519 + ML-DSA-65 + ML-KEM-768
│   │   ├── storage/store.py       # Dual Supabase Postgres (pg8000) + SQLite workspace store
│   │   └── payments/x402.py       # HTTP 402 (Base USDC x402 + Bittensor Gamma) gate
│   └── tests/                     # 14 pytest integration, forensics, isolation & batch tests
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
