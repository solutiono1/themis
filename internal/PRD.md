# Themis — Product Requirements Document (PRD)

> **Product Name:** Themis  
> **Tagline:** Post-Quantum Verifiable Trade, Cargo & Claim Intelligence powered by Bittensor  
> **Version:** 0.1 (Hackathon MVP + Production SaaS Foundation)  
> **Last Updated:** 2026-12-14

---

## 1. Problem Statement
Global importers, freight forwarders, B2B marketplaces, and commercial/cargo insurers lose tens of billions annually across two connected verification blind spots:
1. **Pre-Shipment Fraud & Trade Non-Compliance:** Forged bills of lading, manipulated factory/QA inspection photos, counterfeit goods, shell/sanctioned suppliers, and misdeclared HS codes or inflated invoices.
2. **Post-Delivery Claim & Warranty Fraud:** Generative-AI-altered damage photos, doctored repair invoices, fabricated storm/port-delay excuses, and repeat claims across fragmented portals.

Existing Web2 tools are siloed, expensive, blind to modern generative-AI image tampering, and do not provide long-term cryptographically verifiable audit trails. Raw Bittensor subnets solve pieces of this at lower cost, but enterprises cannot integrate 7 incompatible subnet protocols or expose sensitive PII/trade docs without confidential compute, bounded SLAs, USD billing, and quantum-resistant archival proofs.

---

## 2. Target Customers (ICP)
- **Primary Buyers:** Cargo & marine insurers, third-party logistics (3PL) / freight forwarders, cross-border B2B marketplaces, and customs brokerage / trade-finance compliance teams.
- **End Users:** Claims adjusters, trade compliance officers, procurement risk analysts, and backend risk-automation engineers (via REST API & webhooks).

---

## 3. Core Product Workflows (MVP Scope)

### Workflow 1: Pre-Shipment & Supplier Gate (`/audit/shipment`)
**Inputs:**
- Supplier / exporter name, domain, country, port of origin/destination, shipment date
- Commercial invoice / Bill of Lading / packing list (PDF, image, or structured JSON)
- Pre-shipment inspection / product photos (1+ images)

**Automated Pipeline:**
1. **Context Compression (`SN114 SOMA/Bitts`):** Compresses multi-page customs/invoice text if exceeding threshold tokens while preserving line items and clauses.
2. **Confidential Extraction (`SN4 Targon` / `SN64 Chutes` TEE VLM):** Extracts supplier details, itemized SKUs, quantities, unit prices, totals, HS codes, and math discrepancies.
3. **Media Forensics (`SN34 BitMind`):** Scores inspection/product photos and scanned doc images for AI generation, splicing, or synthetic tampering.
4. **Supplier & Adverse-Media Corroboration (`SN22 Desearch` + `SN13 Data Universe`):** Verifies company footprint, domain/registration signals, and historical Reddit/X/web fraud or counterfeit mentions.
5. **Trade & Disruption Signals (`SN45 AlphaRidge`):** Evaluates port/route/commodity news and disruption context for the declared corridor and dates.
6. **PQC Evidence Dossier (`Themis Sealing Engine`):** Emits an itemized risk score (`APPROVE`, `HOLD_FOR_REVIEW`, `REJECT`), cited evidence per subnet, and a downloadable **PQ-Signed JSON Dossier** (`Ed25519 + ML-DSA`).

### Workflow 2: Post-Delivery Cargo & Damage Claim Gate (`/audit/claim`)
**Inputs:**
- Claim ID, shipment/policy reference, incident location, incident date, claimed cause (e.g., water/hail/impact damage, port delay, shortage)
- Damage photos (1+ images) and repair/replacement invoice or quote

**Automated Pipeline:**
1. **Media Forensics (`SN34 BitMind`):** Detects AI-generated/edited damage photos or tampered receipt scans.
2. **Invoice & Damage Extraction (`SN4 Targon` / `SN64 Chutes`):** Extracts claimed damages, parts, labor rates, invoice arithmetic errors, and cross-checks visual damage severity against claimed repair cost.
3. **Physical-World Corroboration (`SN22 Desearch` + `SN13 Data Universe` + `SN45 AlphaRidge`):** Checks whether the claimed weather event, port congestion, highway incident, or repair vendor actually matches public records, news, and social reports on that date/location.
4. **Adjudication & PQ Seal:** Outputs verdict (`AUTO_APPROVE`, `ESCALATE_SIU`, `DENY`), line-item flags, latency/cost ledger vs. Web2 cloud baseline, and a **PQ-Signed Evidence Dossier** + standalone offline verifier.

### Workflow 3: Public Dossier Verifier (`/verify`)
- Any auditor, reinsurer, or customs partner can paste/upload a Themis JSON Dossier (or Dossier ID) and independently verify both its **SHA-256 content digest** and its **Ed25519 + NIST ML-DSA** hybrid signature right in the browser or via API.

---

## 4. Non-Functional & Hackathon Scoring Requirements
- **Real Working Demo Without Fragile Keys:** Every subnet adapter must support **Live Mode** (calling real Bittensor subnet APIs when configured) and **Deterministic Fallback/Replay Mode** (clearly labeled as simulated/cached in UI badges so judges never see a broken screen if a free-tier rate limit hits, while real live API calls are verified and demonstrated).
- **Transparent Provenance:** Never mask simulated data as live data; every subnet step card displays its live vs. fallback execution mode, exact latency (ms), and raw response hash.
- **Setup & Docs:** One-command local dev setup, automated backend & PQC test suite, clean README, GTM pitch, and 3-minute demo video.

---

## 5. Post-Hackathon Business Model ($100M+ Trajectory)
- **Pricing:** Usage-based per-audit / per-claim API fee ($0.50–$5.00/case depending on media/TEE depth, vs. $25–$150 manual adjuster/broker review) + Enterprise SaaS compliance seats + PQ-archival vault retention tier.
- **Moat:** Cross-claim duplicate image/entity graph + specialized multi-subnet routing + hybrid PQ verifiable compliance dossiers accepted by reinsurers and customs brokers.
