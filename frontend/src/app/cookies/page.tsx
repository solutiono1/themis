import Link from "next/link";

export default function CookiesPage() {
  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-16 space-y-8">
      <div className="space-y-2 border-b border-[#E5E3DD] pb-6">
        <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
          Browser Storage · Last Updated December 22, 2026
        </p>
        <h1 className="font-editorial text-4xl sm:text-5xl text-[#141413]">Cookie Policy</h1>
      </div>

      <div className="space-y-6 text-sm text-[#3D3B37] leading-relaxed">
        <p>
          Themis does <strong>not</strong> set advertising, cross-site tracking, or third-party
          analytics cookies. We use strictly essential browser storage keys only:
        </p>

        <div className="rounded-xl bg-white border border-[#E5E3DD] overflow-hidden">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-[#E5E3DD] bg-[#F8F7F4] font-mono uppercase text-[10px] text-[#8C8980]">
                <th className="py-2.5 px-4">Key</th>
                <th className="py-2.5 px-4">Storage</th>
                <th className="py-2.5 px-4">Purpose</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E5E3DD]">
              <tr>
                <td className="py-3 px-4 font-mono text-[#141413]">themis_workspace_id</td>
                <td className="py-3 px-4 font-mono text-[#66645E]">localStorage</td>
                <td className="py-3 px-4 text-[#66645E]">
                  Your random guest workspace ID. Anyone with it can open your guest cases.
                </td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-mono text-[#141413]">sb-*-auth-token</td>
                <td className="py-3 px-4 font-mono text-[#66645E]">localStorage</td>
                <td className="py-3 px-4 text-[#66645E]">
                  Keeps you signed in. Set by Supabase only if you sign in.
                </td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-mono text-[#141413]">themis_cookie_consent_v1</td>
                <td className="py-3 px-4 font-mono text-[#66645E]">localStorage</td>
                <td className="py-3 px-4 text-[#66645E]">
                  Remembers your acknowledgement of this storage notice.
                </td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-mono text-[#141413]">themis_verify_dossier</td>
                <td className="py-3 px-4 font-mono text-[#66645E]">sessionStorage</td>
                <td className="py-3 px-4 text-[#66645E]">
                  Temporarily passes a selected dossier JSON to /verify for offline client-side
                  verification; clears when the tab closes.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div className="pt-4 border-t border-[#E5E3DD]">
        <Link href="/" className="font-mono text-xs text-[#66645E] hover:text-[#141413]">
          ← Return to Themis
        </Link>
      </div>
    </div>
  );
}
