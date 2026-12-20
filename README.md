<div align="center">

<img src="docs/screenshots/landing.png" width="880" alt="Themis landing page" />

# Themis

**Verify every shipment and cargo claim before money moves.**

One privacy-preserving adjudication engine across eight Bittensor subnets, sealed with post-quantum signatures anyone can verify offline in a browser.

_Eight subnets. One sealed verdict._

[How it works](#how-it-works) · [Try it in two minutes](#try-it-in-two-minutes) · [Trust model](#trust-model) · [What is real](#what-is-real-and-what-is-not)

Built for the **2026 Bittensor Global Hackathon** (Build with Bittensor Subnets) · MIT License

</div>

---

## The idea

Global trade compliance and marine cargo insurance bleed billions every year to the same handful of tricks: forged bills of lading, newly registered shell suppliers, inflated repair invoices, and AI-edited or recycled damage photos submitted across separate policies.

Today's checks rely on slow, fragmented Web2 vendors that cost $14+ per audit, require uploading raw commercial invoices and policyholder PII into third-party clouds, and hand back an unsigned PDF nobody can prove was not altered later.

**Themis** runs both gates in one engine: a **Pre-Shipment & Customs Gate** before cargo moves, and a **Post-Delivery Cargo Claim Gate** before payouts settle. Sensitive documents stay inside hardware-attested Trusted Execution Environments (TEEs), public OSINT subnets corroborate real-world events in parallel, and every verdict is sealed with hybrid classical + post-quantum signatures verifiable 100% offline.

## Live workbench

Run any built-in scenario or upload your own PDF invoice, bill of lading, or cargo damage photo. Every subnet trace, forensic flag, Finney block anchor, and compute-cost comparison streams into one workspace.

<div align="center">
<img src="docs/screenshots/workbench.png" width="880" alt="Themis Command Workbench showing a completed 8-subnet cargo claim audit with live SN28 SayGM Phala TDX TEE flags and Bittensor Finney block anchor" />
</div>

<p align="center"><sub>A live run of the Port of Long Beach cargo claim scenario: 71/100 composite risk, ESCALATE TO SIU, 4/8 live subnets, Finney block anchor #9,765,884, and $0.058 compute cost vs $14.25 Web2 baseline.</sub></p>

## How it works

Suppose a cold-chain importer submits a $64,800 marine claim after an alleged hailstorm at the Port of Long Beach, attaching a PDF repair invoice and damage photos.

1. **Local document & media forensics:** Themis extracts PDF text and producer metadata (`pypdf`), inspects uploaded images for EXIF anomalies, editor tags, and C2PA Content Credentials aligned with EU AI Act Art. 50 (`Pillow`), and checks a 64-bit perceptual `dHash` graph in SQLite to catch recycled or recompressed photos reused across separate cases.
2. **TEE privacy boundary:** Raw invoices, policy numbers, and photos route strictly to hardware enclaves (SN28 SayGM on Phala Intel TDX, SN4 Targon, and SN64 Chutes). Non-TEE OSINT subnets receive stripped entity, port, and date queries only.
3. **Parallel 8-subnet corroboration:** Eight Bittensor subnets run concurrently inside isolated async circuit-breakers: context compression (SN114), multimodal TEE forensics (SN28), enclave verification (SN4), line-item and HS-code arithmetic (SN64), live web corroboration (SN22), HTTP/2 X and Reddit adverse-media stream (SN13), keyless Bittensor Finney block header anchoring (SN19), and trade corridor disruption signals (SN45).
4. **Post-quantum sealing and vaulting:** The dossier is canonicalized (RFC-8785), hashed with SHA-256, and signed with both **Ed25519** and **NIST FIPS 204 ML-DSA-65**. Sensitive payloads are encrypted into a vault envelope using **NIST FIPS 203 ML-KEM-768 + AES-256-GCM**.
5. **Zero-trust offline verification:** Export the signed JSON dossier and load it into `/verify`. The browser recomputes SHA-256 and verifies both Ed25519 and ML-DSA-65 locally with zero backend calls. Mutate a single field (such as the risk score or verdict) and all three checks fail immediately.

## The case ledger

Every sealed audit is archived in SQLite alongside its canonical SHA-256 digest, ML-KEM vault envelope, and perceptual image fingerprints, with one-click permanent deletion for data-privacy requests.

<div align="center">
<img src="docs/screenshots/cases.png" width="880" alt="Themis PQ-Sealed Case Ledger backed by SQLite and ML-KEM-768 vault" />
</div>

<p align="center"><sub>PQ-Sealed Case Ledger at <code>/cases</code> with direct forensic dossier inspection and GDPR/data-deletion purge support.</sub></p>

## The name

*Themis* is the Greek titaness of divine law, order, and the balanced scales. Every customs filing and insurance claim comes down to the same question: when you weigh the invoice, the photos, the weather, and the supplier record side by side, do the scales actually balance?

## Why this needs Bittensor

No single Web2 cloud gives you Intel TDX confidential vision, decentralized real-time social streams, live web corroboration, on-chain block anchoring, and competitive inference for roughly six cents per audit.

Bittensor turns each of those capabilities into an open, competing digital commodity market. Themis orchestrates eight of them in parallel (~$0.058 per audit vs ~$14.25 across legacy Web2 compliance and OSINT APIs). Take Bittensor out, and you are back to slow, opaque, single-vendor silos.

## Trust model

- **Strict PII minimization:** `minimize_for_osint` strips raw invoice text, claimant names, and policy numbers before any non-TEE OSINT subnet is queried.
- **Post-quantum retention safety:** Customs filings and marine reinsurance dossiers carry 7 to 10 year legal retention mandates. Sealing with NIST `ML-DSA-65` and encrypting vaults with `ML-KEM-768` protects archives against Harvest Now, Decrypt Later threats.
- **No silent degradation:** Every subnet adapter runs inside an explicit timeout and retry circuit-breaker. If an upstream key is unconfigured or returns HTTP 402, Themis labels that subnet `FALLBACK` transparently and never fakes a `LIVE` status.
- **Right to erasure:** `DELETE /api/v1/cases/{case_id}` (and the Case Ledger UI) permanently purges both the sealed dossier and its associated `media_hashes`.

## Try it in two minutes

Requires Python 3.11+ and Node.js 20+. Runs out of the box with zero API keys (deterministic fallback mode), or live across Bittensor subnets as soon as keys are added to `backend/.env`.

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

Interactive OpenAPI docs are available immediately at `http://127.0.0.1:8010/docs`.

### 2. Start the Next.js frontend

```bash
cd frontend
npm install
# Set NEXT_PUBLIC_THEMIS_API_URL=http://127.0.0.1:8010 in frontend/.env.local
npm run dev -- --port 3001
```

Open `http://localhost:3001`, click **Open Workbench**, run the **AI-Edited Hail & Water Cargo Claim (SIU Escalation)** scenario, then click **Verify Offline** and press **Simulate 1-Field Tamper** to watch SHA-256, Ed25519, and NIST ML-DSA-65 fail live in the browser.

### 3. Connect an AI agent (MCP) or metered client (x402 / Gamma)

Themis ships a native stdio Model Context Protocol server exposing `themis_audit_shipment`, `themis_audit_claim`, `themis_verify_dossier`, and `themis_list_cases`:

```bash
cd backend
python -m app.mcp_server
```

For autonomous machine-to-machine billing, query the HTTP 402 metered quote and audit endpoints:

```bash
curl http://127.0.0.1:8010/api/v1/metered/pricing
```

## What is real and what is not

| Component | Status today |
| :--- | :--- |
| **SN28 SayGM** (Phala Intel TDX TEE + multimodal vision) | **LIVE (`HTTP 200`)** with API key in `backend/.env` |
| **SN13 Macrocosmos Data Universe** (pure-Python HTTP/2 `h2`) | **LIVE (`HTTP 200`)** with API key in `backend/.env` |
| **SN4 Targon** (`/tha/v3/orgs` + `/region` enclave check) | **LIVE (`HTTP 200`)** with API key in `backend/.env` |
| **SN19 Blockmachine** (keyless Finney JSON-RPC block anchor) | **LIVE (`HTTP 200`)** with zero API keys required |
| **SN22 Desearch** & **SN64 Chutes** | **Live-wired**, awaiting optional account credits (`HTTP 402` falls back cleanly) |
| **SN114 SOMA/Bitts** & **SN45 AlphaRidge** | **Deterministic local adapters** with circuit-breaker parity |
| **PDF / EXIF / C2PA / 64-bit dHash Fraud Graph** | **Real** (`pypdf`, `Pillow`, SQLite `media_hashes`) |
| **Hybrid PQC (`ML-DSA-65` + `Ed25519`, `ML-KEM-768` + `AES-256-GCM`)** | **Real** (`@noble/post-quantum` + `cryptography`), verified offline in browser |
| **MCP Server (`app.mcp_server`) & HTTP 402 (`x402` + Gamma)** | **Real** stdio JSON-RPC 2.0 server and metered REST gate |

## Project layout

```text
themis/
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI routes (audit, cases, delete, verify, x402)
│   │   ├── mcp_server.py          # Native stdio MCP server for AI agents
│   │   ├── engine/orchestrator.py # Async 8-subnet orchestrator & risk scoring
│   │   ├── subnets/adapters.py    # 8 Bittensor subnet adapters + PII minimization
│   │   ├── forensics/analyzer.py  # pypdf, EXIF/C2PA, and 64-bit dHash fraud graph
│   │   ├── pqc/                   # RFC-8785 canonicalizer, Ed25519 + ML-DSA-65 + ML-KEM-768
│   │   └── payments/x402.py       # HTTP 402 (Base USDC x402 + Bittensor Gamma) gate
│   └── tests/                     # 12 pytest integration & PQC verification tests
├── frontend/
│   └── src/
│       ├── app/                   # Landing (/), /workbench, /cases, /cases/[id], /verify, legal
│       ├── components/            # AppShell sidebar, Navbar, WorkbenchClient, DossierViewer
│       └── lib/pqcVerify.ts       # 100% client-side offline SHA-256 + Ed25519 + ML-DSA-65 verifier
└── docs/screenshots/              # Real desktop screenshots of the live application
```

## License

MIT. See [LICENSE](LICENSE).
