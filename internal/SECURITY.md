# Themis — Security & Post-Quantum Cryptography Architecture

> **Last Updated:** 2026-12-22

---

## 1. Threat Model & Core Security Guarantees

1. **PII / Commercial IP Leakage to Public Miners:**
   - *Risk:* Sending unredacted bills of lading, tax IDs, bank details, or policyholder PII to arbitrary anonymous miners violates GDPR, HIPAA, and corporate NDAs.
   - *Control:* Case text goes to **SayGM SN28** (plus up to two photos) and **Chutes SN64**. Both advertise confidential computing, but **Themis does not verify attestation**, so every dossier records `tee_attestation_verified: false`. **Targon SN4** receives no case data. Search subnets (**Desearch SN22**, **Data Universe SN13**) receive **minimized/redacted entity queries** (company name, port, date, city, event type)—never raw customer PII or full invoices.
2. **Long-Term Evidence Tampering & "Harvest Now, Decrypt Later" (7–10 Year Retention):**
   - *Risk:* Customs filings, trade-finance audits, and insurance claim records must remain legally verifiable and confidential for up to 10 years. Classical RSA/ECDSA signatures and key exchanges captured today risk future quantum forgery or decryption.
   - *Control:* **Hybrid Post-Quantum Sealing & Encryption** using finalized NIST standards.
3. **API Key & Secret Isolation:**
   - All Bittensor subnet keys (`CHUTES_API_KEY`, `BITMIND_API_KEY`, `DESEARCH_API_KEY`, `TARGON_API_KEY`, `MACROCOSMOS_API_KEY`, `ALPHARIDGE_API_KEY`, `BITTS_API_KEY`) live strictly server-side in `backend/.env` (gitignored) and are never exposed to `frontend/` or client bundles.
4. **Signing Keys:**
   - Hosted servers load keys from `THEMIS_KEYS_JSON` or `THEMIS_KEY_FILE` and refuse to start without them. Verifiers accept only trusted key IDs (`THEMIS_TRUSTED_KEY_IDS`, `NEXT_PUBLIC_THEMIS_TRUSTED_KEY_IDS`).
5. **Workspaces:**
   - Account workspaces need a Supabase access token that the backend checks. Guest workspaces are random IDs that act as passwords.
6. **Plaintext Dossier:**
   - Claimant, policy number, invoice text, narrative, line items and bank details stay out of the readable dossier. They are kept only in the ML-KEM vault, when it is on. Rows created before this change still hold them.
7. **Payments:**
   - Off by default. In `x402` mode a facilitator verifies and settles each payment, and each payment can be used once.
8. **Database:**
   - The Postgres server certificate is always verified on public hosts, and RLS is enabled on all tables with no policies.
9. **Abuse Limits:**
   - Per-caller and total audit rate limits, body size, attachment count, text length and image pixel limits. Counters are per process.
10. **Input Validation & Upload Safety:**
   - Enforce MIME allowlists (`image/png`, `image/jpeg`, `image/webp`, `application/pdf`, `application/json`), strict max file size (`10 MB` default), and filename sanitization on all uploaded claim/shipment artifacts.

---

## 2. Post-Quantum Cryptography (PQC) Design

### A. Hybrid Evidence Dossier Signatures (NIST FIPS 204 `ML-DSA` + `Ed25519`)
Every finalized Themis Dossier computes a canonical JSON representation (RFC 8785, excluding the `signature` block), hashes it with **SHA-256**, and signs the digest with **two independent keys**:
1. **Classical:** `Ed25519` (via Python `cryptography` / Node WebCrypto or `@noble/curves`)
2. **Post-Quantum:** `ML-DSA-65` (NIST FIPS 204, Security Category 3)

**Verification Rule:** Both signatures MUST pass against the canonical dossier hash and the signer MUST be a trusted key for a dossier to display `PQ-VERIFIED`. If either classical or post-quantum crypto is ever broken, the other still guarantees integrity.

### B. Post-Quantum Evidence Vault Encapsulation (NIST FIPS 203 `ML-KEM` + `AES-256-GCM`)
When archiving sensitive raw invoices/claim attachments or preparing encrypted vault exports:
1. Generate an ephemeral shared secret via **ML-KEM-768** (NIST FIPS 203) encapsulation against the organization's public encapsulation key.
2. Derive a 256-bit symmetric key via **HKDF-SHA256** and encrypt the payload with **AES-256-GCM** (authenticated encryption with associated data binding the `case_id` and `dossier_sha256`).

### C. Implementation Library Note (Verified Dec 14, 2026)
- **Frontend & Backend PQC Engine (`@noble/post-quantum`):** Audited pure-JS/TS NIST FIPS 203 (`ml_kem768`) and FIPS 204 (`ml_dsa65`) with zero native DLLs. Runs natively in the browser (`/verify`) and via a local Node CLI/worker invoked by FastAPI, guaranteeing identical NIST test vectors end-to-end and avoiding Windows Application Control blocks on unsigned `.pyd` binaries (`pqcrypto` was tested and confirmed blocked by Windows App Control on this host).
- **Classical Primitives (`cryptography` in Python 3.12):** Verified working on this host for `Ed25519`, `AES-256-GCM`, and `HKDF-SHA256`.
