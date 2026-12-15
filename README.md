# Themis

**Post-Quantum Verifiable Trade, Cargo & Commercial Claim Integrity Platform — powered by Bittensor.**

Built for the **2026 Bittensor Global Hackathon** (*Build with Bittensor Subnets* track).

## Architecture Overview
- **Frontend (`frontend/`):** Next.js (TypeScript, App Router, Tailwind CSS) — Case Workbench, Live 7-Subnet Pipeline Trace, Forensic Dossier Viewer, and pure browser-side Post-Quantum Signature Verifier.
- **Backend (`backend/`):** Python 3.12 + FastAPI — Multi-subnet async orchestrator (**SN34 BitMind**, **SN4 Targon**, **SN64 Chutes**, **SN22 Desearch**, **SN13 Data Universe**, **SN45 AlphaRidge**, **SN114 SOMA/Bitts**) + NIST **FIPS 203 (`ML-KEM`)** & **FIPS 204 (`ML-DSA`) + `Ed25519`** hybrid sealing engine.
- **Internal Engineering & Continuity Docs (`internal/`):** PRD, Architecture, Security, Design, Plan, Agent rules, and Handoff tracker.

## Quickstart
See [`internal/PLAN.md`](./internal/PLAN.md) and [`internal/HANDOFF.md`](./internal/HANDOFF.md) for current build status and setup commands.
