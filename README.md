# Themis

**Post-Quantum Verifiable Trade Compliance, Cargo Integrity & Commercial Claim Adjudication — powered by Bittensor.**

Built for the **2026 Bittensor Global Hackathon** (*Track 3: Build with Bittensor Subnets*).

---

## Why Themis Exists

Importers, freight forwarders, B2B marketplaces, and marine/cargo insurers lose tens of billions annually at two connected checkpoints of the exact same shipment lifecycle:

1. **Pre-Shipment & Customs Gate:** Forged bills of lading, AI-manipulated factory/QA photos, misclassified hazardous HS codes, inflated commercial invoices, and shell/offshore supplier wire diversion.
2. **Post-Delivery Cargo & Damage Claim Gate:** Generative-AI-edited damage photos, doctored repair invoices, and fabricated storm/port-delay narratives.

Existing Web2 risk tools are siloed, expensive (\$10–\$150/case), blind to generative image tampering, and do not produce long-term quantum-resistant audit trails required for 7–10 year customs and reinsurance retention mandates.

**Themis** orchestrates **8 Bittensor subnets** behind one enterprise REST API and Workbench, enforces **TEE-only routing for PII**, anchors every case to a live **Bittensor Finney block**, and seals every verdict with hybrid **Ed25519 + NIST FIPS 204 `ML-DSA-65`** signatures and **NIST FIPS 203 `ML-KEM-768`** vault encryption.

---

## Multi-Subnet Architecture

```mermaid
flowchart LR
    UI["Next.js Workbench & Offline /verify"] --> API["FastAPI Orchestrator"]
    API --> SN114["SN114 SOMA/Bitts<br/>Packet Compression"]
    SN114 --> FanOut["Parallel Fan-Out (Circuit-Breakers + PII Guard)"]
    FanOut --> SN28["SN28 SayGM<br/>Phala Intel TDX TEE Forensics"]
    FanOut --> SN4["SN4 Targon<br/>Confidential Enclave Guard"]
    FanOut --> SN64["SN64 Chutes<br/>Line-Item & HS-Code Audit"]
    FanOut --> SN22["SN22 Desearch<br/>Live Web & Incident Check"]
    FanOut --> SN13["SN13 Data Universe<br/>HTTP/2 X Adverse Media"]
    FanOut --> SN19["SN19 Blockmachine<br/>Finney Block Anchor"]
    FanOut --> SN45["SN45 AlphaRidge<br/>Corridor Disruption Signals"]
    SN28 & SN4 & SN64 & SN22 & SN13 & SN19 & SN45 --> Adj["Adjudicator + PQC Seal<br/>(Ed25519 + ML-DSA-65 + ML-KEM-768)"]
    Adj --> DB["SQLite Case Ledger + PQ JSON Dossier"]
```

### Bittensor Subnets Orchestrated

| NetUID | Subnet | Role in Themis | Privacy Boundary | Mode |
| :---: | :--- | :--- | :--- | :--- |
| **SN28** | **SayGM** | Phala Intel TDX TEE multimodal media/document forensics & fraud reasoning (`claude-sonnet-5` / `gpt-6-luna`) | Hardware TEE | Live HTTP + Fallback |
| **SN13** | **Data Universe (Macrocosmos)** | Live HTTP/2 (`h2`) X stream sweep for adverse media, fraud chatter & weather/port activity | PII-Minimized OSINT | Live HTTP/2 + Fallback |
| **SN4** | **Targon** | Confidential Compute enclave & region verification (`/tha/v3/orgs`, `/tha/v3/region`) + PII boundary | Hardware TEE | Live HTTP + Fallback |
| **SN19** | **Blockmachine** | Keyless decentralized Bittensor Finney JSON-RPC (`chain_getHeader`) anchoring every dossier to live block height & state root | Public Chain State | Live Keyless RPC |
| **SN22** | **Desearch** | Real-time web corroboration of storms, port closures & supplier domain legitimacy | PII-Minimized OSINT | Live HTTP + Fallback |
| **SN64** | **Chutes** | Serverless TEE LLM + deterministic line-item arithmetic & HS-code verification | Hardware TEE | Live HTTP + Fallback |
| **SN114** | **SOMA / Bitts.io** | Pre-fanout packet & multi-page document compression | TEE Boundary | Deterministic Adapter |
| **SN45** | **AlphaRidge** | Maritime corridor, port congestion & disruption risk signals | PII-Minimized OSINT | Deterministic Adapter |

> **Honest Execution Transparency:** Themis never masks fallback data as live data. Every subnet card in the UI and every entry in the PQ-signed dossier explicitly records `mode: "live" | "fallback"`, `status: "ok" | "degraded"`, exact `latency_ms`, and `raw_digest`.

---

## Post-Quantum Cryptographic Guarantees

- **Hybrid Dossier Signatures (`Ed25519 + ML-DSA-65`, NIST FIPS 204):** Every finalized dossier is canonicalized (RFC-8785 number-normalized sorted JSON), hashed with `SHA-256`, and signed with both `Ed25519` and `ML-DSA-65`.
- **Encrypted Evidence Vault (`ML-KEM-768 + HKDF-SHA256 + AES-256-GCM`, NIST FIPS 203):** Sensitive raw invoices and claim narratives are encapsulated with `ML-KEM-768` before archival storage.
- **Zero-Trust Offline Browser Verifier (`/verify`):** Auditors, customs brokers, or reinsurers can upload any exported `.json` dossier and verify `SHA-256`, `Ed25519`, and `ML-DSA-65` purely in the browser via `@noble/post-quantum` with **zero backend call**.

---

## Quickstart (Local Development)

### Prerequisites
- Python `3.12+`
- Node.js `20.19+` and `npm`

### 1. Configure Environment
```powershell
Copy-Item .env.example backend\.env
```
Add your optional Bittensor subnet API keys (`SAYGM_API_KEY`, `MACROCOSMOS_API_KEY`, `TARGON_API_KEY`, `DESEARCH_API_KEY`, `CHUTES_API_KEY`) to `backend/.env`. **`SN19 Blockmachine` works keyless out of the box**, and any unkeyed subnet runs in transparent deterministic fallback mode.

### 2. Start the FastAPI Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8010
```
*(macOS/Linux: use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.)*

### 3. Start the Next.js Frontend
```powershell
cd frontend
npm install
# Optional: point frontend to backend port (defaults to http://127.0.0.1:8000)
"NEXT_PUBLIC_THEMIS_API_URL=http://127.0.0.1:8010" | Out-File -Encoding ascii .env.local
npm run dev
```

### 4. Run Automated Tests & Checks
```powershell
# Backend unit & integration tests (PQC sign/verify/tamper, ML-KEM vault, PII guard, MIME guard, 8-subnet pipeline)
cd backend
.\.venv\Scripts\python.exe -m pytest -v

# Frontend lint & production build
cd ..\frontend
npm run lint
npm run build
```

---

## API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service status & configured subnet key booleans (no secrets) |
| `GET` | `/api/v1/pqc/public-keys` | Public `Ed25519`, `ML-DSA-65`, and `ML-KEM-768` verification/encapsulation keys |
| `GET` | `/api/v1/demos` | Lists 3 built-in enterprise shipment & claim demo scenarios |
| `POST` | `/api/v1/demos/{scenario_id}/run` | Runs a demo scenario end-to-end across all 8 subnets + PQ seal |
| `POST` | `/api/v1/audit/shipment` | Workflow 1: Pre-Shipment & Customs Gate |
| `POST` | `/api/v1/audit/claim` | Workflow 2: Cargo & Damage Claim Adjudication |
| `GET` | `/api/v1/cases` & `/api/v1/cases/{id}` | SQLite Case Ledger & individual dossier/vault retrieval |
| `POST` | `/api/v1/verify` | Server-side canonical `SHA-256` + `Ed25519` + `ML-DSA-65` verification |
| `GET` | `/api/v1/metered/pricing` | `x402` Base USDC & Bittensor `Gamma` per-audit pricing schedule |
| `POST` | `/api/v1/metered/audit/shipment` & `/claim` | HTTP `402 Payment Required` (`x402` v1) metered enterprise audit endpoints |

---

## Forensic Engine & Native MCP Server

- **Deterministic Artifact Forensics (`backend/app/forensics/analyzer.py`):** Extracts text & producer metadata from uploaded PDFs (`pypdf`), inspects EXIF/PNG/C2PA Content Credentials & AI-editor tags (`Pillow`), and computes 64-bit perceptual `dHash` fingerprints stored in SQLite (`media_hashes`) to catch recycled/recompressed damage photos across separate claims.
- **Native MCP Server (`python -m app.mcp_server`):** Exposes `themis_audit_shipment`, `themis_audit_claim`, `themis_verify_dossier`, and `themis_list_cases` over stdio JSON-RPC 2.0 for Claude Desktop, Cursor, and autonomous enterprise agents:
  ```json
  {
    "mcpServers": {
      "themis": {
        "command": "python",
        "args": ["-m", "app.mcp_server"],
        "cwd": "./backend"
      }
    }
  }
  ```

---

## Documentation & License
- Full engineering docs, PRD, security architecture, and go-to-market pitch live in [`internal/`](./internal/).
- Licensed under the [MIT License](./LICENSE).
