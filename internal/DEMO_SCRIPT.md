# Themis — 3-Minute Demo Video Script

> **Goal:** Prove real enterprise utility, live multi-subnet Bittensor orchestration, Finney block anchoring, and offline post-quantum tamper detection in under 3 minutes.

---

## 0:00 – 0:30 | Hook & Problem
- **Visual:** Show `Themis` Workbench (`/`).
- **Voiceover:** *"Importers, freight forwarders, and cargo insurers lose billions every year to forged bills of lading, misdeclared hazardous HS codes, and AI-edited damage photos. Web2 fraud checks cost \$15–\$150 a case, miss generative AI edits, and don't survive 10-year compliance audits. **Themis** solves both Pre-Shipment Customs Compliance and Post-Delivery Claim Adjudication using **8 Bittensor subnets** and **NIST Post-Quantum Cryptography**."*

## 0:30 – 1:15 | Live Demo 1: Cargo Damage Claim Adjudication
- **Visual:** Click **"AI-Edited Hail & Water Cargo Claim (SIU Escalation)"**.
- **Voiceover:** *"Let's run a real $64,800 marine cargo claim. Themis compresses the packet (`SN114`), enforces PII-stripped OSINT queries, and fans out in parallel across **SN28 SayGM** inside a Phala Intel TDX TEE, **SN4 Targon** confidential compute, **SN13 Data Universe** live HTTP/2 X stream, **SN19 Blockmachine** Finney RPC, **SN64 Chutes**, **SN22 Desearch**, and **SN45 AlphaRidge**."*
- **Point out on screen:**
  - Verdict: **`ESCALATE TO SIU` (`70/100` Risk Score)**
  - Live badges (`LIVE` vs transparent `FALLBACK`), Finney Block Anchor (`#9,752,xxx`), and **99.6% compute savings** vs. Web2 APIs.
  - Expand `SN28 SayGM` and `SN13 Data Universe` trace cards to show real live findings.

## 1:15 – 1:55 | Live Demo 2: Pre-Shipment & Customs Gate
- **Visual:** Click **"Forged Bill of Lading + Shell Supplier (High Risk)"**, then click **Open Forensic Dossier** (`/cases/[id]`).
- **Voiceover:** *"On the pre-shipment side, Themis catches hazardous lithium batteries misclassified under plastic HS code `3926.90`, an arithmetic mismatch, offshore wire-change instructions inside the TEE, and a disposable domain — blocking a $185,000 fraudulent wire before cargo moves."*
- **Visual:** Click the **PQC Seal & ML-KEM Vault** tab showing `Ed25519 + ML-DSA-65` (FIPS 204) and `ML-KEM-768 + AES-256-GCM` (FIPS 203).

## 1:55 – 2:40 | Zero-Trust Offline Browser PQC Tamper Proof
- **Visual:** Click **Verify Offline in Browser** (`/verify`).
- **Voiceover:** *"Customs records and reinsurance files must stay tamper-proof for 7–10 years. Here in `/verify`, our browser independently checks `SHA-256`, `Ed25519`, and NIST `ML-DSA-65` using `@noble/post-quantum` with **zero backend calls** — all three pass. Watch what happens if someone alters a single risk score or verdict..."*
- **Visual:** Click **Simulate 1-Field Tamper** → all three checks flip red (`FAIL`). Click **Restore Original** → all three flip green (`PASS`).

## 2:40 – 3:00 | Close & Business Model
- **Visual:** Show Case Ledger (`/cases`) or Architecture slide.
- **Voiceover:** *"Themis bridges real Web2 trade & insurance budgets directly into Bittensor subnets with ~99% lower compute cost, TEE privacy, and post-quantum auditability. Open-source on GitHub — ready for pilots."*
