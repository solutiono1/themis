# Themis — Brutal Track 3 Audit & High-Impact Upgrade Roadmap

> **Date:** 2026-12-20  
> **Target Track:** Build with Bittensor Subnets (110 points max: 100 base + 10 multi-subnet bonus)

---

## 1. Honest Score Audit Against All 110 Track 3 Points

| Judging Criterion | Weight | Current State | Main Gap Holding Us Back |
| :--- | :---: | :--- | :--- |
| **Product Relevance & Utility** | 20% | Strong unified niche (0 gallery overlap) | Uploaded PDFs aren't parsed into text yet; real uploaded photos lack EXIF/C2PA & duplicate-photo checks |
| **Effective Use of Subnets + Bonus** | 20% + 10 | 4 live `HTTP 200` (`SN28`, `SN13`, `SN4`, `SN19`), 2 `402` degraded (`SN22`, `SN64`), 2 deterministic (`SN114`, `SN45`) | Need **5+ genuinely LIVE subnets** with zero `402 DEGRADED` warnings to lock the full **+10 bonus** |
| **Creativity & Innovation** | 15% | Hybrid NIST `ML-DSA-65` + `ML-KEM-768` + offline `/verify` | Adding **C2PA / EXIF + Perceptual-Hash Cross-Claim Duplicate Graph** makes fraud catching real on any file |
| **Technical Execution & Reliability** | 15% | 7/7 pytest, 0 lint errors, Python→JS PQC verified | Degraded `402` badges hurt visual reliability; real PDF/image extraction elevates execution |
| **Design & User Experience** | 10% | Basic scaffold (flagged by user) | Needs dedicated user-directed institutional UI/UX redesign |
| **Competitive Advantage** | 10% | Strong (TEE + PQC + Finney anchor) | Top gallery rivals (`TaoShield`, `CADENCE`) + Judge Aleksander (`SN114`) ship **MCP servers** |
| **Growth & Commercialization** | 10% | Strong SaaS economics (99.6% compute savings) | Adding **x402 (USDC HTTP 402)** + **Bittensor Gamma ($1 credit)** metered endpoint proves real M2M Web3+Web2 monetization |

---

## 2. Prioritized High-ROI Backend Upgrades (Before UI/UX Redesign)

### Upgrade 1 — Real Forensic Engine on Any Uploaded File *(Highest Product Value)*
1. **Real PDF Text Extraction (`pypdf`):** Extract text directly from uploaded PDF commercial invoices, Bills of Lading, and repair quotes into the TEE pipeline (`SN114` -> `SN28`/`SN4`/`SN64`).
2. **Real Image Metadata, C2PA & Software-Tamper Inspection (`Pillow` / binary marker scan):**
   - Extract camera EXIF make/model, GPS, original timestamp vs. claimed incident date, and editing software tags (`Adobe Photoshop`, `GIMP`, `Midjourney`, `DALL-E`, `Stable Diffusion`, `C2PA` / `JUMBF` Content Credentials presence — aligned with EU AI Act Article 50).
3. **Cross-Claim Perceptual-Hash Duplicate Fraud Graph (SQLite `media_hashes` table):**
   - Compute 64-bit `dHash` (perceptual image fingerprint) + `SHA-256` on every uploaded image.
   - If the same (or slightly cropped/recompressed) damage photo or Bill of Lading appears in a second case, immediately trigger **`CROSS-CASE DUPLICATE MEDIA DETECTED`** linking the prior `case_id`.

### Upgrade 2 — Native `themis-mcp` Server *(Directly Targets Judge Aleksander SN114 & Top Rivals)*
- Expose a clean Python MCP server (`backend/app/mcp_server.py`) with 4 tools:
  - `themis_audit_shipment`
  - `themis_audit_claim`
  - `themis_verify_dossier`
  - `themis_list_cases`
- Allows Claude Desktop, Cursor, or enterprise TMS/insurance AI agents to invoke Themis directly.

### Upgrade 3 — x402 (USDC) + Bittensor Gamma Metered Endpoint *(2026 Commercialization Rail)*
- Add `/api/v1/metered/audit/shipment` and `/api/v1/metered/audit/claim` implementing the open **HTTP `402 Payment Required` (`x402`)** discovery contract (returning structured Base USDC payment requirements + equivalent Bittensor **Gamma** $1 service-credit quote when `X-PAYMENT` header is absent, and issuing a payment receipt inside the PQ-signed dossier when verified/authorized).

### Upgrade 4 — Lock In 5+ Genuine `LIVE` Bittensor Subnets (Zero `402` Degraded Noise)
- Claim Desearch's free **$20 "Support in Public"** credits (`SN22`) so **`SN28`, `SN13`, `SN4`, `SN19`, and `SN22`** are all **5/5 genuinely `HTTP 200 LIVE`**!
- Cleanly distinguish active live subnets vs. optional unkeyed/unfunded adapters in telemetry so the UI highlights the **5 live subnets** cleanly without alarming `DEGRADED 402` badges.
