# Themis — Agent & Orchestrator Handoff

> **Last Updated:** 2026-12-20 04:48 UTC+1  
> **Current Phase:** Phase 3 Complete → Ready for PR #1–#3 Review, Live Browser Inspection & Phase 4 (`Hardening, Pitch, Docs & Submission`)  
> **Workspace Path:** `C:\Users\USER\themis`  
> **Active Git Branch:** `feat/phase-3-frontend-ui` (stacked on `feat/phase-2-live-subnets`)

---

## 1. Current Verified State
- **Git & PR Stack (all authored strictly as `solutiono1`):**
  - `main` (`4749ea5`) — Phase 0 baseline
  - PR #1 (`feat/phase-1-core-engine` → `main`) — Open, awaiting user merge approval
  - PR #2 (`feat/phase-2-live-subnets` → `feat/phase-1-core-engine`) — Open, awaiting user merge approval
  - PR #3 (`feat/phase-3-frontend-ui` → `feat/phase-2-live-subnets`) — Phase 3 Next.js UI & browser PQC verifier
- **Backend (`pytest`: 6/6 passed):**
  - JCS whole-number float normalization added to `backend/app/pqc/canonical.py` so Python `json.dumps` and JS `JSON.stringify` produce byte-identical SHA-256 digests.
  - 4 subnets live (`HTTP 200`): `SN28 SayGM`, `SN13 Data Universe` (HTTP/2 `h2`), `SN4 Targon` (`/tha/v3`), `SN19 Blockmachine` (Finney JSON-RPC). `SN22 Desearch` & `SN64 Chutes` ready for optional credits.
- **Frontend (`npm run lint`: 0 errors, `npm run build`: passed):**
  - `src/lib/types.ts`, `src/lib/api.ts`, `src/lib/pqcVerify.ts` (`@noble/post-quantum/ml-dsa.js` + `@noble/curves/ed25519.js` + WebCrypto `SHA-256`).
  - `src/app/page.tsx` + `src/components/WorkbenchClient.tsx` — Pre-Shipment Gate & Cargo Claim Gate intake, file upload, 3 one-click demo buttons, live 8-subnet trace grid, Finney block anchor, and cost-savings telemetry.
  - `src/app/cases/page.tsx` & `src/app/cases/[id]/page.tsx` + `src/components/DossierViewer.tsx` — Case Ledger & 4-tab Forensic Dossier viewer.
  - `src/app/verify/page.tsx` — Pure client-side PQC verifier with interactive 1-field tamper simulation & restore.

---

## 2. How to Run Locally (2 Terminals)
1. **Backend (`:8000`):**
   ```powershell
   cd C:\Users\USER\themis\backend
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
   ```
2. **Frontend (`:3000`):**
   ```powershell
   cd C:\Users\USER\themis\frontend
   npm run dev
   ```

---

## 3. Exact Next Tasks (Phase 4 — Final Polish & Submission)
1. User tests the live UI locally (`http://localhost:3000`) and approves merging PR #1, #2, and #3 into `main` (and requests any UI/UX refinements).
2. Polish public `README.md` with architecture diagram, setup steps, live subnet table, MIT `LICENSE`, and GTM short pitch.
3. Record 3-minute walkthrough demo video (Pre-Shipment Gate → Claim Gate → Live 8-Subnet Trace + Finney Anchor → Browser Offline PQC Tamper Proof).
4. Submit on HackQuest under **Build with Bittensor Subnets** before Jan 12, 2027, 11:59 PM UTC+8.
