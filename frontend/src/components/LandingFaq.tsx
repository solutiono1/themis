"use client";

import { useState } from "react";
import { Plus, X } from "lucide-react";

const FAQ_ITEMS = [
  {
    q: "How does Themis protect sensitive invoices and policyholder PII?",
    a: "Raw invoices, bills of lading, and claim narratives route strictly to hardware-attested TEE enclaves (SN28 SayGM Phala Intel TDX, SN4 Targon, SN64 Chutes). Non-TEE OSINT subnets (SN13, SN22, SN45) receive stripped entity and port/location queries only.",
  },
  {
    q: "How can an external auditor verify a dossier without trusting Themis?",
    a: "Every dossier is canonicalized (RFC-8785), hashed with SHA-256, and signed with both Ed25519 and NIST FIPS 204 ML-DSA-65. Anyone can upload the exported JSON to /verify and validate all three checks 100% locally in the browser.",
  },
  {
    q: "How does the cross-claim duplicate fraud graph work?",
    a: "Every uploaded damage photo or scanned document is fingerprinted with both SHA-256 and a 64-bit perceptual dHash stored in SQLite. Even recompressed photos reused across separate policies trigger an immediate cross-case escalation.",
  },
  {
    q: "Can AI agents and ERP systems integrate directly?",
    a: "Yes. Themis ships a native stdio Model Context Protocol server (python -m app.mcp_server) alongside REST endpoints and an HTTP 402 (x402 Base USDC and Bittensor Gamma) metered billing gate.",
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
    a: "Every audit queries SN19 Blockmachine's keyless Bittensor Finney JSON-RPC for the live block height, parent hash, and state root, binding the sealed dossier to an immutable on-chain time window.",
  },
  {
    q: "What happens if an uploaded PDF or photo has been edited with AI?",
    a: "Themis extracts text and producer metadata from PDFs (flagging online editors), scans images for EXIF anomalies, C2PA Content Credentials (EU AI Act Art. 50), and AI-generator tags, and runs multimodal TEE vision inspection via SN28 SayGM.",
  },
  {
    q: "What happens if one Bittensor subnet times out or hits a rate limit?",
    a: "Every subnet runs inside an isolated async circuit-breaker with explicit timeouts and transient retry backoff. If one upstream degrades, Themis falls back cleanly and labels that subnet transparently as FALLBACK without crashing the audit.",
  },
  {
    q: "How does Themis pricing compare to legacy Web2 fraud checks?",
    a: "Running an 8-subnet decentralized audit costs roughly $0.06 in subnet compute versus $14+ in fragmented Web2 cloud and OSINT APIs, enabling transparent per-audit metering via Base USDC (x402) or Bittensor Gamma credits.",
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
