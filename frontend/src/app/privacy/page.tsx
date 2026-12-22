import Link from "next/link";

export default function PrivacyPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-16 space-y-8">
      <div className="space-y-2 border-b border-[#E5E3DD] pb-6">
        <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
          Privacy &amp; Data Controls · Last Updated December 22, 2026
        </p>
        <h1 className="font-editorial text-4xl sm:text-5xl text-[#141413]">Privacy Policy</h1>
      </div>

      <div className="space-y-6 text-sm text-[#3D3B37] leading-relaxed">
        <section className="space-y-2">
          <h2 className="font-semibold text-[#141413]">1. Where Case Data Goes</h2>
          <p>
            When their keys are enabled, SN28 SayGM and SN64 Chutes receive the case text you
            submit, including names, policy numbers, invoice text and claim narratives. SN28 also
            receives up to two photos. These providers advertise secure hardware, but Themis does
            not verify it. SN13 Data Universe and SN22 Desearch receive company names, places,
            dates and event types only. SN4 Targon and SN19 Blockmachine receive no case data.
          </p>
          <p>
            Cases are stored in a Postgres database hosted by Supabase. The readable dossier leaves
            out claimant names, policy numbers, invoice text, narratives and line items. If you keep
            the vault option on, those fields are stored encrypted with a key held by the Themis
            server; if you turn it off, they are not stored. Supplier and vendor names, places,
            amounts and file names stay readable. Cases created before December 22, 2026 may still
            contain private fields in readable form until they are deleted.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="font-semibold text-[#141413]">2. Third-Party SDK Audit</h2>
          <p>
            Themis contains <strong>zero</strong> third-party advertising trackers, behavioral
            analytics SDKs, or session-replay scripts. The frontend uses Next.js,
            React, Tailwind CSS, Lucide icons, jsPDF, the Noble cryptography packages
            (`@noble/post-quantum`, `@noble/curves`) and the Supabase client. If you sign in,
            Supabase processes your email address and session.
          </p>
        </section>

        <section className="space-y-2">
          <h2 className="font-semibold text-[#141413]">3. Children&apos;s Privacy</h2>
          <p>
            Themis is strictly for commercial users aged 18+. We do not knowingly collect or process
            data from minors.
          </p>
        </section>

        <section id="data-deletion" className="space-y-2 rounded-xl bg-white border border-[#E5E3DD] p-5">
          <h2 className="font-semibold text-[#141413]">4. Data Deletion &amp; Unsubscribe Rights</h2>
          <p>
            You may permanently delete any stored case dossier and its associated perceptual image
            fingerprints (`media_hashes`) at any time via the delete action in the{" "}
            <Link href="/cases" className="underline text-[#141413]">
              Case Ledger
            </Link>{" "}
            or by sending <code>DELETE /api/v1/cases/&#123;case_id&#125;</code>. Themis does not
            send unsolicited marketing emails; any future transactional or alert emails include a
            one-click unsubscribe link.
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
