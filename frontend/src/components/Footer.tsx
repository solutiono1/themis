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
            <p className="font-mono text-[10px] text-[#8C8980] pt-1">
              © 2026 Themis · Open-Source MIT · Commercial B2B Use (18+)
            </p>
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
                  GitHub & MCP Docs
                </a>
              </li>
            </ul>
          </div>

          {/* Legal & Trust Column */}
          <div className="md:col-span-3 space-y-2.5">
            <div className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
              Legal & Trust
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
                <Link href="/privacy#data-deletion" className="hover:text-[#141413] transition-colors">
                  Data Deletion Requests
                </Link>
              </li>
            </ul>
          </div>
        </div>
      </div>

      {/* Signature Image 7 Architectural Vertical Bar Edge */}
      <div className="w-full opacity-75">
        <SignalBars height={72} />
      </div>
    </footer>
  );
}
