"use client";

import { useState } from "react";
import { Plus, Minus } from "lucide-react";

const FAQ_ITEMS = [
  {
    q: "01. How does Themis protect sensitive invoices and policyholder PII?",
    a: "Raw invoices, bills of lading, and claim narratives route strictly to hardware-attested TEE enclaves (SN28 SayGM Phala Intel TDX, SN4 Targon, SN64 Chutes). Non-TEE OSINT subnets (SN13, SN22, SN45) receive stripped entity and port/location queries only.",
  },
  {
    q: "02. How can an external auditor verify a dossier without trusting Themis?",
    a: "Every dossier is canonicalized (RFC-8785), hashed with SHA-256, and signed with both Ed25519 and NIST FIPS 204 ML-DSA-65. Anyone can upload the exported JSON to /verify and validate all three checks 100% locally in the browser.",
  },
  {
    q: "03. How does the cross-claim duplicate fraud graph work?",
    a: "Every uploaded damage photo or scanned document is fingerprinted with both SHA-256 and a 64-bit perceptual dHash stored in SQLite. Even recompressed photos reused across separate policies trigger an immediate cross-case escalation.",
  },
  {
    q: "04. Can AI agents and ERP systems integrate directly?",
    a: "Yes. Themis ships a native stdio Model Context Protocol server (python -m app.mcp_server) alongside REST endpoints and an HTTP 402 (x402 Base USDC + Bittensor Gamma) metered billing gate.",
  },
  {
    q: "05. How do I delete stored case data and media fingerprints?",
    a: "You can permanently purge any case dossier and its associated media_hashes directly from the Case Ledger or via DELETE /api/v1/cases/{case_id}.",
  },
];

export function LandingFaq() {
  const [openIdx, setOpenIdx] = useState<number | null>(0);

  return (
    <div className="divide-y divide-[#E5E3DD] border-y border-[#E5E3DD]">
      {FAQ_ITEMS.map((item, idx) => {
        const isOpen = openIdx === idx;
        return (
          <div key={item.q} className="bg-white/60 hover:bg-white transition-colors">
            <button
              type="button"
              onClick={() => setOpenIdx(isOpen ? null : idx)}
              className="w-full flex items-center justify-between gap-4 px-5 py-4 text-left"
            >
              <span className="text-sm font-medium text-[#141413]">{item.q}</span>
              {isOpen ? (
                <Minus className="h-4 w-4 text-[#66645E] shrink-0" />
              ) : (
                <Plus className="h-4 w-4 text-[#66645E] shrink-0" />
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
