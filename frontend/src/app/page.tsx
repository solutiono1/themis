import Image from "next/image";
import Link from "next/link";
import {
  ArrowRight,
  ShieldCheck,
  FileSearch,
  Layers,
  Fingerprint,
  Lock,
  Terminal,
  Blocks,
  Coins,
  Cpu,
} from "lucide-react";
import { SignalBars } from "@/components/SignalBars";
import { LandingFaq } from "@/components/LandingFaq";

const SUBNET_LOGOS = [
  { name: "SayGM", logo: "/logos/saygm.png" },
  { name: "Macrocosmos", logo: "/logos/macrocosmos.png" },
  { name: "Targon", logo: "/logos/targon.png" },
  { name: "Blockmachine", logo: "/logos/blockmachine.png" },
  { name: "Desearch", logo: "/logos/desearch.png" },
  { name: "Chutes", logo: "/logos/chutes.png" },
  { name: "Bitts", logo: "/logos/bitts.png" },
  { name: "AlphaRidge", logo: "/logos/alpharidge.png" },
];

const CAPABILITIES = [
  {
    eyebrow: "PRE-SHIPMENT GATE",
    title: "Customs & Supplier Audit",
    body: "Cross-check commercial invoices, hazardous HS codes, and shell domains before cargo moves.",
    icon: FileSearch,
  },
  {
    eyebrow: "CLAIM GATE",
    title: "Cargo & Damage Adjudication",
    body: "Verify repair quotes, storm timelines, and damage photos against live web and social signals.",
    icon: ShieldCheck,
  },
  {
    eyebrow: "PERCEPTUAL GRAPH",
    title: "Cross-Claim dHash Detection",
    body: "Catch recycled or recompressed damage photos submitted across separate insurance policies.",
    icon: Fingerprint,
  },
  {
    eyebrow: "DOCUMENT FORENSICS",
    title: "PDF, EXIF & C2PA Scanner",
    body: "Extract PDF text, flag editor metadata, and detect C2PA manifests aligned with EU AI Act Art. 50.",
    icon: Layers,
  },
  {
    eyebrow: "POST-QUANTUM SEAL",
    title: "FIPS 203 & FIPS 204 Vault",
    body: "Seal dossiers with Ed25519 + ML-DSA-65 and encrypt sensitive payloads via ML-KEM-768.",
    icon: Lock,
  },
  {
    eyebrow: "AGENTIC RAILS",
    title: "Native MCP & x402 / Gamma",
    body: "Invoke audits from Claude or ERP agents via stdio MCP or HTTP 402 USDC and Gamma billing.",
    icon: Terminal,
  },
];

const SPECS = [
  { label: "Bittensor Subnets", value: "8", sub: "Parallel async orchestration", icon: Cpu },
  { label: "Hybrid Signature", value: "FIPS 204", sub: "Ed25519 + NIST ML-DSA-65", icon: ShieldCheck },
  { label: "Vault Encryption", value: "FIPS 203", sub: "ML-KEM-768 + AES-256-GCM", icon: Lock },
  { label: "Duplicate Detection", value: "64-bit", sub: "Perceptual dHash + SHA-256", icon: Fingerprint },
  { label: "Chain Anchoring", value: "SN19", sub: "Keyless Finney block header", icon: Blocks },
  { label: "Metered Settlement", value: "HTTP 402", sub: "Base USDC (x402) + Gamma", icon: Coins },
];

export default function LandingPage() {
  return (
    <div className="w-full overflow-x-hidden">
      {/* 1. Full-Viewport Editorial Hero with Edge-to-Edge SignalBars */}
      <section className="min-h-[calc(100svh-4rem)] w-full flex flex-col justify-between">
        <div className="flex-1 flex flex-col items-center justify-center px-4 sm:px-6 lg:px-8 max-w-[1200px] mx-auto text-center py-12 sm:py-16">
          <h1 className="font-editorial text-5xl sm:text-6xl lg:text-[78px] leading-[1.02] tracking-[-0.02em] text-[#141413] max-w-3xl mx-auto">
            Verify every shipment and cargo claim.
          </h1>

          <p className="text-sm sm:text-base text-[#66645E] max-w-xl mx-auto mt-5 leading-relaxed">
            One privacy-preserving adjudication engine across eight Bittensor subnets, sealed with
            post-quantum signatures verifiable offline.
          </p>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
            <Link href="/workbench" className="btn-primary group">
              <span>Open Workbench</span>
              <ArrowRight className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-0.5" />
            </Link>
            <Link href="/verify" className="btn-secondary">
              <ShieldCheck className="h-4 w-4 text-[#66645E]" />
              <span>Verify Dossier Offline</span>
            </Link>
          </div>
        </div>

        {/* Full-Bleed Edge-to-Edge Architectural Signal-Bar Strip */}
        <div className="w-full">
          <SignalBars height={164} />
        </div>
      </section>

      {/* 2. Borderless Free-Flowing Real Subnet Logos Marquee */}
      <section className="py-10 sm:py-12">
        <p className="text-center font-mono text-[10px] uppercase tracking-[0.14em] text-[#8C8980] mb-7 px-4">
          Orchestrated Directly Across Bittensor Subnets
        </p>
        <div
          className="relative w-full max-w-[1200px] mx-auto overflow-hidden"
          style={{
            maskImage:
              "linear-gradient(to right, transparent, black 10%, black 90%, transparent)",
            WebkitMaskImage:
              "linear-gradient(to right, transparent, black 10%, black 90%, transparent)",
          }}
        >
          <div className="animate-subnet-marquee items-center gap-12 sm:gap-16 py-2">
            {[...SUBNET_LOGOS, ...SUBNET_LOGOS].map((s, idx) => (
              <div
                key={`${s.name}-${idx}`}
                className="inline-flex items-center gap-2.5 shrink-0 opacity-80 hover:opacity-100 transition-opacity"
              >
                <Image
                  src={s.logo}
                  alt={`${s.name} logo`}
                  width={26}
                  height={26}
                  className="h-6 w-6 rounded object-contain"
                />
                <span className="text-sm font-medium tracking-tight text-[#3D3B37]">
                  {s.name}
                </span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 3. Atmospheric Burnished-Bronze Feature Showcase */}
      <section className="max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-20">
        <div className="max-w-xl mb-10">
          <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
            Unified Shipment Lifecycle
          </p>
          <h2 className="font-editorial text-3xl sm:text-5xl leading-[1.06] text-[#141413] mt-2">
            Eight subnets. One sealed verdict.
          </h2>
          <p className="text-sm sm:text-[15px] text-[#66645E] mt-3 leading-relaxed">
            Route PII strictly through hardware TEEs while OSINT subnets corroborate real-world
            weather, ports, and suppliers in parallel.
          </p>
          <div className="mt-5">
            <Link href="/workbench" className="btn-primary group">
              <span>Run Live Demo</span>
              <ArrowRight className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-0.5" />
            </Link>
          </div>
        </div>

        <div className="relative rounded-2xl overflow-hidden bronze-frame p-4 sm:p-10 lg:p-12 border border-[#3D220A]/40">
          <Image
            src="/bronze-backdrop.jpg"
            alt="Warm burnished bronze architectural backdrop"
            fill
            className="object-cover opacity-55 mix-blend-luminosity pointer-events-none select-none"
            priority
          />

          <div className="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
            <div className="lg:col-span-6 rounded-xl bg-white border border-[#E5E3DD] shadow-[0_24px_54px_rgba(20,12,4,0.28)] p-5 sm:p-6 flex flex-col justify-between space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#E5E3DD] pb-3.5">
                <div>
                  <span className="font-mono text-[10px] uppercase tracking-wider text-[#8C8980]">
                    CLM-2026-4410 · CARGO CLAIM GATE
                  </span>
                  <h3 className="text-sm font-semibold text-[#141413] mt-0.5">
                    Port of Long Beach | $64,800 Claim
                  </h3>
                </div>
                <span className="font-mono text-[10px] font-semibold px-2 py-1 rounded bg-[#FEF2F2] text-[#DC2626] border border-[#FECACA]">
                  ESCALATE SIU · 70/100
                </span>
              </div>

              <div className="space-y-2.5 text-xs">
                {[
                  {
                    sn: "SN28 SayGM",
                    note: "Phala Intel TDX TEE flagged tampered invoice and edited damage photo",
                  },
                  {
                    sn: "SN4 Targon",
                    note: "Confidential enclave verified (Austin, Dallas); PII stripped",
                  },
                  {
                    sn: "SN13 Data Universe",
                    note: "Live HTTP/2 X stream shows normal port traffic with zero hail reports",
                  },
                  {
                    sn: "SN19 Blockmachine",
                    note: "Anchored dossier window to live Bittensor Finney block header",
                  },
                ].map((row) => (
                  <div
                    key={row.sn}
                    className="flex items-start gap-3 p-2.5 rounded-lg bg-[#F8F7F4] border border-[#E5E3DD]"
                  >
                    <span className="h-2 w-2 rounded-full mt-1.5 shrink-0 bg-[#16A34A]" />
                    <div>
                      <span className="font-mono text-[11px] font-semibold text-[#141413]">
                        {row.sn}
                      </span>
                      <p className="text-[#66645E] mt-0.5">{row.note}</p>
                    </div>
                  </div>
                ))}
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-[#E5E3DD] font-mono text-[11px] text-[#66645E]">
                <span className="inline-flex items-center gap-1.5 text-[#16A34A] font-medium">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Ed25519 + ML-DSA-65 Sealed
                </span>
                <span>$0.058 vs $14.25 Web2</span>
              </div>
            </div>

            <div className="lg:col-span-6 rounded-xl bg-white border border-[#E5E3DD] shadow-[0_24px_54px_rgba(20,12,4,0.28)] p-5 sm:p-6 flex flex-col justify-between space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#E5E3DD] pb-3.5">
                <div>
                  <span className="font-mono text-[10px] uppercase tracking-wider text-[#8C8980]">
                    VERIFIABLE DOSSIER &amp; AGENT RAILS
                  </span>
                  <h3 className="text-sm font-semibold text-[#141413] mt-0.5">
                    Offline Browser Proof + MCP Tooling
                  </h3>
                </div>
                <span className="font-mono text-[10px] px-2 py-1 rounded bg-[#ECFDF3] text-[#16A34A] border border-[#BBF7D0]">
                  FIPS 203 / 204
                </span>
              </div>

              <div className="rounded-lg bg-[#141413] text-[#F5F4F1] p-4 font-mono text-[11px] leading-relaxed overflow-x-auto">
                <div className="text-[#8C8980] mb-1.5">
                  # Zero-trust verification &amp; MCP tool call
                </div>
                <div>{`{`}</div>
                <div className="pl-3">{`"algorithm": "Ed25519+ML-DSA-65",`}</div>
                <div className="pl-3">{`"vault_kem": "ML-KEM-768",`}</div>
                <div className="pl-3">{`"dhash_duplicate_matches": 0,`}</div>
                <div className="pl-3">{`"metered_rails": ["x402-base-usdc", "bittensor-gamma"],`}</div>
                <div className="pl-3 text-[#4ADE80]">{`"offline_browser_verify": true`}</div>
                <div>{`}`}</div>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                <span className="text-xs text-[#66645E]">
                  Mutate a single field and every signature fails instantly.
                </span>
                <Link
                  href="/verify"
                  className="font-mono text-[11px] font-semibold text-[#141413] hover:text-[#9A5B1A] whitespace-nowrap transition-colors"
                >
                  Try Tamper Test →
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 4. 6-Card Capabilities Bento Grid */}
      <section id="capabilities" className="max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-16">
        <div className="text-center max-w-xl mx-auto mb-12">
          <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
            What Themis Verifies
          </p>
          <h2 className="font-editorial text-3xl sm:text-5xl leading-[1.06] text-[#141413] mt-2">
            Built for real-world trade integrity.
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {CAPABILITIES.map(({ eyebrow, title, body, icon: Icon }) => (
            <div
              key={title}
              className="rounded-xl bg-white border border-[#E5E3DD] hover:border-[#C8C4BA] p-6 flex flex-col justify-between gap-6 transition-all duration-200 hover:-translate-y-0.5 hover:shadow-[0_8px_24px_rgba(20,20,19,0.05)]"
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-[10px] uppercase tracking-[0.1em] text-[#8C8980]">
                  {eyebrow}
                </span>
                <span className="h-2 w-2 rounded-[2px] bg-[#16A34A]" />
              </div>

              <div className="h-11 w-11 rounded-lg bg-[#F5F4F1] border border-[#E5E3DD] flex items-center justify-center text-[#141413]">
                <Icon className="h-5 w-5" />
              </div>

              <div>
                <h3 className="text-base font-semibold text-[#141413]">{title}</h3>
                <p className="text-sm text-[#66645E] mt-1.5 leading-relaxed">{body}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 5. 6-Card Verifiable Architecture Specs */}
      <section id="architecture" className="max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-16">
        <div className="text-center max-w-xl mx-auto mb-12">
          <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
            Architecture Specifications
          </p>
          <h2 className="font-editorial text-3xl sm:text-5xl leading-[1.06] text-[#141413] mt-2">
            Verifiable down to the byte.
          </h2>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {SPECS.map(({ label, value, sub, icon: Icon }) => (
            <div
              key={label}
              className="rounded-xl bg-white border border-[#E5E3DD] p-6 flex flex-col justify-between gap-5"
            >
              <div className="flex items-center justify-between">
                <Icon className="h-4 w-4 text-[#66645E]" />
                <span className="font-mono text-[10px] uppercase tracking-wider text-[#8C8980]">
                  {label}
                </span>
              </div>
              <div>
                <div className="font-editorial text-4xl text-[#141413] tabular-nums">{value}</div>
                <p className="text-xs font-mono text-[#66645E] mt-1">{sub}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* 6. Editorial Accordion FAQ (10 Questions, Closed by Default) */}
      <section className="max-w-[960px] mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-16">
        <div className="text-center mb-10">
          <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
            Questions Worth Asking
          </p>
          <h2 className="font-editorial text-3xl sm:text-5xl text-[#141413] mt-2">
            Before we get to work.
          </h2>
        </div>

        <LandingFaq />
      </section>

      {/* 7. Bottom Burnished-Bronze Inset CTA Banner */}
      <section className="max-w-[1200px] mx-auto px-4 sm:px-6 lg:px-8 pt-8 pb-4">
        <div className="relative rounded-2xl overflow-hidden bronze-frame p-5 sm:p-10 lg:p-12 border border-[#3D220A]/40">
          <Image
            src="/bronze-backdrop.jpg"
            alt="Burnished bronze backdrop"
            fill
            className="object-cover opacity-50 mix-blend-luminosity pointer-events-none select-none"
          />
          <div className="relative z-10 rounded-xl bg-white border border-[#E5E3DD] shadow-[0_24px_54px_rgba(20,12,4,0.28)] px-5 py-9 sm:py-12 text-center max-w-3xl mx-auto">
            <p className="font-mono text-[10px] uppercase tracking-[0.14em] text-[#8C8980]">
              Start Auditing in Seconds
            </p>
            <h2 className="font-editorial text-3xl sm:text-5xl text-[#141413] mt-2">
              Ready for tamper-evident proof?
            </h2>
            <p className="text-sm text-[#66645E] max-w-md mx-auto mt-3">
              Run a pre-shipment or cargo claim audit live across Bittensor subnets and verify the
              post-quantum seal right in your browser.
            </p>
            <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
              <Link href="/workbench" className="btn-primary group">
                <span>Launch Workbench</span>
                <ArrowRight className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-0.5" />
              </Link>
              <Link href="/cases" className="btn-secondary">
                <span>Browse Case Ledger</span>
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
