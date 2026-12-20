"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowRight } from "lucide-react";
import { getHealth } from "@/lib/api";
import type { HealthResponse } from "@/lib/types";

const NAV_LINKS = [
  { href: "/#capabilities", label: "What We Verify" },
  { href: "/#architecture", label: "Subnets" },
  { href: "/cases", label: "Case Ledger" },
  { href: "/verify", label: "PQC Verifier" },
];

export function Navbar() {
  const pathname = usePathname();
  const [health, setHealth] = useState<HealthResponse | null>(null);

  useEffect(() => {
    let active = true;
    getHealth()
      .then((res) => {
        if (active) setHealth(res);
      })
      .catch(() => {
        // Offline badge handled quietly
      });
    return () => {
      active = false;
    };
  }, []);

  const configured = health
    ? Object.values(health.subnets_live_configured).filter(Boolean).length
    : null;

  return (
    <header className="sticky top-0 z-40 border-b border-[#E5E3DD] bg-[#F5F4F1]/90 backdrop-blur-md">
      <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-6">
        {/* Left: Brand Mark + Uppercase Mono Links (Image 7 layout) */}
        <div className="flex items-center gap-8">
          <Link href="/" className="flex items-center gap-2.5 group">
            <Image
              src="/themis-logo.png"
              alt="Themis emblem"
              width={28}
              height={28}
              className="rounded-md border border-[#E5E3DD] group-hover:border-[#141413] transition-colors"
            />
            <span className="font-mono text-xs font-semibold tracking-[0.16em] uppercase text-[#141413]">
              THEMIS
            </span>
          </Link>

          <nav className="hidden md:flex items-center gap-6">
            {NAV_LINKS.map((item) => {
              const active =
                !item.href.includes("#") &&
                (item.href === "/" ? pathname === "/" : pathname.startsWith(item.href));
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`font-mono text-[11px] uppercase tracking-[0.09em] transition-colors ${
                    active
                      ? "text-[#141413] font-semibold"
                      : "text-[#66645E] hover:text-[#141413]"
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>
        </div>

        {/* Right: Subtle Live Pill + Obsidian Primary CTA */}
        <div className="flex items-center gap-3">
          {configured !== null && (
            <span className="hidden lg:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border border-[#E5E3DD] bg-white font-mono text-[10px] uppercase tracking-wider text-[#66645E]">
              <span className="h-1.5 w-1.5 rounded-full bg-[#16A34A]" />
              {configured}/8 Subnets Ready
            </span>
          )}

          <Link
            href="/workbench"
            className="btn-primary group !py-2 !px-3.5 !text-xs"
          >
            <span>Open Workbench</span>
            <ArrowRight className="h-3.5 w-3.5 transition-transform duration-200 group-hover:translate-x-0.5" />
          </Link>
        </div>
      </div>
    </header>
  );
}
