"use client";

import { useState } from "react";
import { Plus, X } from "lucide-react";

const FAQ_ITEMS = [
  {
    q: "How does Themis protect sensitive invoices and policyholder PII?",
    a: "Claimant names, policy numbers, invoice text and line items are left out of the readable dossier and kept in an encrypted vault. During an audit, case text is sent to SN28 SayGM and SN64 Chutes, and up to two photos to SN28. Themis does not verify that those providers run in secure hardware. Web and social searches only receive company, place, date and event names.",
  },
  {
    q: "How can an external auditor verify a dossier without trusting Themis?",
    a: "Every dossier is canonicalized (RFC-8785), hashed with SHA-256, and signed with both Ed25519 and NIST FIPS 204 ML-DSA-65. Anyone can upload the exported JSON to /verify and check the hash, both signatures and the signer locally in the browser. The site only accepts dossiers signed by a trusted Themis key.",
  },
  {
    q: "How does the cross-claim duplicate fraud graph work?",
    a: "Every uploaded damage photo or scanned document is fingerprinted with both SHA-256 and a 64-bit perceptual dHash stored with your workspace. A recompressed copy of a photo from an earlier case in the same workspace is flagged. Workspaces are never compared with each other.",
  },
  {
    q: "Can AI agents and ERP systems integrate directly?",
    a: "Yes. Themis ships a native stdio Model Context Protocol server (python -m app.mcp_server) alongside REST endpoints and paid endpoints that use x402 with USDC on Base when the operator turns them on.",
  },
  {
    q: "How do I delete stored case data and media fingerprints?",
    a: "You can permanently purge any case dossier and its associated media_hashes directly from the Case Ledger or via DELETE /api/v1/cases/{case_id}.",
  },
  {
    q: "Why does Themis use post-quantum cryptography today?",
    a: "Customs filings, marine reinsurance dossiers, and trade-finance audits carry 7 to 10 year legal retention mandates. Sealing dossiers with NIST ML-DSA-65 and encrypting sensitive vaults with ML-KEM-768 protects archives against Harvest Now, Decrypt Later threats.",
  },
  {
    q: "How does Bittensor Finney block anchoring work?",
    a: "Every audit queries SN19 Blockmachine's keyless Bittensor Finney JSON-RPC for the live block height, parent hash, and state root, and stores them in the sealed dossier. This shows the dossier was not made before that block. Nothing is written on-chain.",
  },
  {
    q: "What happens if an uploaded PDF or photo has been edited with AI?",
    a: "Themis extracts text and producer metadata from PDFs (flagging online editors), scans images for EXIF anomalies, C2PA Content Credentials (EU AI Act Art. 50), and AI-generator tags, and sends up to two photos to SN28 SayGM for review when it is configured. Metadata can be removed, so a clean result does not prove a file is genuine.",
  },
  {
    q: "What happens if one Bittensor subnet times out or hits a rate limit?",
    a: "Every subnet runs inside an isolated async circuit-breaker with explicit timeouts and transient retry backoff. If one fails, the audit continues and that check is marked FAILED or NOT RUN, with no score. A low-risk case is approved only if it includes paperwork, a document review ran and an outside search found something. Otherwise it is held for a person to review.",
  },
  {
    q: "What does an audit cost?",
    a: "Each dossier shows an estimated subnet cost for the calls that really ran, next to an estimated price for similar commercial checks. Both are estimates from fixed prices, not invoices.",
  },
];

export function LandingFaq() {
  const [openIdx, setOpenIdx] = useState<number | null>(null);

  return (
    <div className="divide-y divide-[#E5E3DD] border-y border-[#E5E3DD]">
      {FAQ_ITEMS.map((item, idx) => {
        const isOpen = openIdx === idx;
        return (
          <div key={item.q} className="bg-white/60 hover:bg-white transition-colors">
            <button
              type="button"
              onClick={() => setOpenIdx(isOpen ? null : idx)}
              aria-expanded={isOpen}
              className="w-full flex items-center justify-between gap-4 px-5 py-4 text-left"
            >
              <span className="text-sm font-medium text-[#141413]">{item.q}</span>
              {isOpen ? (
                <X className="h-4 w-4 text-[#141413] shrink-0 transition-transform duration-200" />
              ) : (
                <Plus className="h-4 w-4 text-[#66645E] shrink-0 transition-transform duration-200" />
              )}
            </button>
            {isOpen && (
              <div className="px-5 pb-5 text-sm text-[#66645E] leading-relaxed max-w-2xl">
                {item.a}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
