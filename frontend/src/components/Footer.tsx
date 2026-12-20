import Image from "next/image";
import Link from "next/link";
import { SignalBars } from "./SignalBars";

export function Footer() {
  return (
    <footer className="border-t border-[#E5E3DD] bg-[#F5F4F1] mt-20 overflow-hidden">
      <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 pt-14 pb-10">
        <div className="grid grid-cols-1 md:grid-cols-12 gap-10 items-start">
          {/* Brand Column */}
          <div className="md:col-span-6 space-y-3">
            <Link href="/" className="inline-flex items-center gap-2.5">
              <Image
                src="/themis-logo.png"
                alt="Themis emblem"
                width={26}
                height={26}
                className="rounded-md border border-[#E5E3DD]"
              />
              <span className="font-mono text-xs font-semibold tracking-[0.16em] uppercase text-[#141413]">
                THEMIS
              </span>
            </Link>
            <p className="text-xs text-[#66645E] max-w-xs leading-relaxed">
              Post-quantum verifiable trade compliance and cargo claim adjudication orchestrated
              across Bittensor subnets.
            </p>
            <div className="flex items-center gap-3 pt-1">
              <a
                href="https://github.com/solutiono1/themis"
                target="_blank"
                rel="noreferrer"
                aria-label="Themis on GitHub"
                className="inline-flex items-center gap-2 px-2.5 py-1.5 rounded-md border border-[#E5E3DD] bg-white text-[#141413] hover:border-[#141413] transition-colors"
              >
                <svg
                  viewBox="0 0 24 24"
                  aria-hidden="true"
                  className="h-4 w-4 fill-current"
                >
                  <path d="M12 0.297C5.37 0.297 0 5.67 0 12.297c0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12" />
                </svg>
                <span className="font-mono text-[11px] font-medium">GitHub</span>
              </a>
              <span className="font-mono text-[10px] text-[#8C8980]">© 2026 Themis</span>
            </div>
          </div>

          {/* Platform Column */}
          <div className="md:col-span-3 space-y-2.5">
            <div className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
              Platform
            </div>
            <ul className="space-y-2 text-xs text-[#3D3B37]">
              <li>
                <Link href="/workbench" className="hover:text-[#141413] transition-colors">
                  Command Workbench
                </Link>
              </li>
              <li>
                <Link href="/cases" className="hover:text-[#141413] transition-colors">
                  Case Ledger
                </Link>
              </li>
              <li>
                <Link href="/verify" className="hover:text-[#141413] transition-colors">
                  Offline PQC Verifier
                </Link>
              </li>
              <li>
                <a
                  href="https://github.com/solutiono1/themis"
                  target="_blank"
                  rel="noreferrer"
                  className="hover:text-[#141413] transition-colors"
                >
                  GitHub &amp; MCP Docs
                </a>
              </li>
            </ul>
          </div>

          {/* Legal & Trust Column */}
          <div className="md:col-span-3 space-y-2.5">
            <div className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
              Legal &amp; Trust
            </div>
            <ul className="space-y-2 text-xs text-[#3D3B37]">
              <li>
                <Link href="/privacy" className="hover:text-[#141413] transition-colors">
                  Privacy Policy
                </Link>
              </li>
              <li>
                <Link href="/terms" className="hover:text-[#141413] transition-colors">
                  Terms of Service
                </Link>
              </li>
              <li>
                <Link href="/cookies" className="hover:text-[#141413] transition-colors">
                  Cookie Policy
                </Link>
              </li>
              <li>
                <Link
                  href="/privacy#data-deletion"
                  className="hover:text-[#141413] transition-colors"
                >
                  Data Deletion Requests
                </Link>
              </li>
            </ul>
          </div>
        </div>
      </div>

      {/* Signature Architectural Vertical Bar Edge */}
      <div className="w-full opacity-75">
        <SignalBars height={72} />
      </div>
    </footer>
  );
}
