# Agent Operating Manual (`AGENTS.md` / `CLAUDE.md`)

> **Read this file and `internal/HANDOFF.md` at the start of every session before making changes.**

---

## 1. Project Identity
- **Project:** **Themis** — Post-Quantum Verifiable Trade, Cargo & Claim Intelligence powered by 7 Bittensor subnets.
- **Root Path:** `C:\Users\USER\themis`
- **Target Hackathon Track:** HackQuest *2026 Bittensor Global Hackathon* → **Build with Bittensor Subnets** (Deadline: Jan 12, 2027, 11:59 PM UTC+8).

---

## 2. Mandatory Continuity & Documentation Rules
1. **Always update `internal/HANDOFF.md`** whenever you finish a milestone, hit a blocker, change ports/dependencies, or before ending a session—so another agent or orchestrator can resume with zero lost context.
2. **Keep `internal/ARCHITECTURE.md`, `internal/SECURITY.md`, and `internal/PLAN.md` in sync** whenever endpoints, subnet adapters, crypto primitives, or milestones change.
3. **Never fabricate verification or live API status:**
   - Every subnet adapter MUST report `mode: "live"` or `mode: "fallback"` honestly.
   - Only report tests, builds, or live subnet calls as passing if you directly executed and observed them pass after your latest edit.

---

## 3. Windows Environment & Tooling Quirks (Verified)
- **OS / Shell:** Windows + PowerShell 5.1 (`;` instead of `&&`).
- **Python 3.12 (`C:\Users\USER\AppData\Local\Programs\Python\Python312\python.exe`):**
  - ⚠️ **IMPORTANT:** Standalone `pip.exe` is blocked by Windows Application Control policy. **ALWAYS** run `python -m pip ...` (or `.\.venv\Scripts\python.exe -m pip ...`), never bare `pip`.
  - ⚠️ **IMPORTANT:** Windows Application Control blocks unsigned third-party native `.pyd` DLLs such as `pqcrypto`. Use `cryptography` (verified working) for Ed25519 / AES-GCM / HKDF, and `@noble/post-quantum` (pure JS/TS, zero native binaries) for NIST ML-DSA-65 and ML-KEM-768 across both backend signing bridge and browser verifier.
- **Node / npm:** `Node v26.13.1`, `npm 11.20.0`.
- **Security:** Never commit `.env` files or API keys. Keep all Bittensor subnet keys in `backend/.env` only.

---

## 4. Mandatory Git & PR Workflow
- **NEVER push directly to `main`.** Always create a dedicated branch per milestone or fix, push the branch, open a PR (once remote is configured), and **wait for explicit user approval before merging**.
- **Author Attribution:** Commit ONLY using the user's configured `git user.name` and `user.email` as the sole author and contributor. **NEVER** add `Co-authored-by:` or any AI contributor trailer/attribution to commit messages or PRs.
