import Link from "next/link";

export default function TermsPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-16 space-y-8">
      <div className="space-y-2 border-b border-[#E5E3DD] pb-6">
        <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
          Legal · Last Updated December 20, 2026
        </p>
        <h1 className="font-editorial text-4xl sm:text-5xl text-[#141413]">Terms of Service</h1>
      </div>

      <div className="space-y-6 text-sm text-[#3D3B37] leading-relaxed">
        <section className="space-y-2">
          <h2 className="font-semibold text-[#141413]">1. Commercial Use &amp; Eligibility (18+)</h2>
          <p>
            Themis is a business-to-business trade compliance and cargo claim verification software
            platform intended strictly for authorized commercial users aged 18 or older. Themis is
            not directed to minors and does not knowingly collect personal data from children under
            18 (or 13/16 under applicable COPPA/GDPR-K rules).
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="font-semibold text-[#141413]">2. Advisory Output &amp; Human Oversight</h2>
          <p>
            Automated risk scores, forensic signals, and subnet traces produced by Themis are
            decision-support aids for compliance officers and claims adjusters. They do not
            constitute legal, underwriting, or customs brokerage advice. Final shipment release or
            claim denial decisions remain the responsibility of the operating organization.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="font-semibold text-[#141413]">3. Authority to Submit Documents</h2>
          <p>
            By submitting invoices, bills of lading, photographs, or narratives into the Workbench
            or API, you represent that you hold lawful authority to process and verify those
            materials.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="font-semibold text-[#141413]">4. Open-Source License &amp; Warranty</h2>
          <p>
            Themis is provided open-source under the MIT License on an &quot;AS IS&quot; basis
            without warranty of uninterrupted uptime or specific SLA guarantees unless separately
            contracted in writing.
          </p>
        </section>
      </div>

      <div className="pt-4 border-t border-[#E5E3DD]">
        <Link href="/" className="font-mono text-xs text-[#66645E] hover:text-[#141413]">
          ← Return to Themis
        </Link>
      </div>
    </div>
  );
}
