# Themis — UI/UX & Design System

> **Last Updated:** 2026-12-14  
> **Aesthetic Direction:** Institutional Trust Meets Forensic Clarity (inspired by Stripe Dashboard, Vanta Compliance, and forensic inspection terminals). Crisp slate/obsidian surfaces, high-contrast status tokens, zero generic crypto neon clichés.

---

## 1. Visual Tokens & Layout
- **Theme:** Deep Slate Institutional Dark (`#0B0F17` canvas, `#111827` cards, `#1F2937` borders) with clean high-contrast typography (`Inter` / `Geist` for UI + `JetBrains Mono` for hashes, NetUIDs, latency, and PQC signatures).
- **Status Palette:**
  - `APPROVE / VERIFIED / PQ-SEALED`: Emerald (`#10B981`)
  - `HOLD_FOR_REVIEW / DEGRADED / FALLBACK`: Amber (`#F59E0B`)
  - `REJECT / ESCALATE_SIU / TAMPERED`: Crimson (`#EF4444`)
  - `TEE / CONFIDENTIAL`: Indigo/Cyan (`#38BDF8`)

---

## 2. Core Screens & User Flows

### Screen 1: Command Workbench (`/`)
- **Mode Switcher:** Toggle cleanly between **Pre-Shipment & Customs Gate** and **Cargo & Damage Claim Adjudication** (plus one-click **Realistic Demo Scenarios**: e.g., *"Clean Electronics Shipment"*, *"Forged BoL + Sanctioned Shell Supplier"*, *"AI-Edited Hail Damage Claim"*).
- **Left Panel — Intake Form:** Entity/shipment metadata, drag-and-drop invoice/BoL/damage photos, policy toggle (*Confidential TEE Only*, *Include Adverse Media*, *PQ Vault Encryption*).
- **Right Panel — Live 7-Subnet Pipeline Trace:** Step-by-step animated cards showing each subnet (`SN114`, `SN34`, `SN4`, `SN64`, `SN22`, `SN13`, `SN45`), execution badge (`LIVE` vs `FALLBACK`), latency (`ms`), confidence score, and cost vs. Web2 baseline.

### Screen 2: Forensic Dossier & Adjudication Report (`/cases/[id]`)
- **Executive Verdict Banner:** Risk Score (`0–100`), Verdict (`APPROVE` / `HOLD` / `ESCALATE_SIU` / `REJECT`), estimated dollar fraud prevented, and Bittensor compute cost vs. Web2 SaaS savings.
- **Evidence Breakdown Tabs:**
  1. *Media & Document Forensics* (`SN34 BitMind` tamper probabilities + annotated flags)
  2. *Invoice & Line-Item Audit* (`SN4/SN64` extracted SKU/HS/math table + discrepancies)
  3. *Real-World & Supplier Corroboration* (`SN22 Desearch` + `SN13 Data Universe` + `SN45 AlphaRidge` citations)
  4. *Cryptographic Proof & PQC Seal* (SHA-256 digest, `Ed25519` + `ML-DSA-65` signature strings, `ML-KEM-768` vault status, and **Download PQ-Signed Dossier JSON** button).

### Screen 3: Independent Zero-Trust Verifier (`/verify`)
- Paste or upload any exported Themis `.json` dossier.
- Runs **pure client-side verification** in the browser (`@noble/post-quantum` ML-DSA + Ed25519 + WebCrypto SHA-256) with zero backend call required, proving tamper-evidence offline.
