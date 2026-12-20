"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { ArrowRight, Menu, X } from "lucide-react";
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
  const isLanding = pathname === "/";
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    if (isLanding) return;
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
  }, [isLanding]);

  const configured = health
    ? Object.values(health.subnets_live_configured).filter(Boolean).length
    : null;

  return (
    <header
      className={`sticky top-0 z-40 w-full transition-colors ${
        isLanding
          ? "bg-[#F5F4F1]/85 backdrop-blur-md"
          : "border-b border-[#E5E3DD] bg-[#F5F4F1]/92 backdrop-blur-md"
      }`}
    >
      <div className="w-full px-4 sm:px-10 lg:px-14 h-16 flex items-center justify-between md:grid md:grid-cols-3">
        {/* Left: Brand Mark */}
        <div className="flex items-center justify-start">
          <Link
            href="/"
            onClick={() => setMobileOpen(false)}
            className="flex items-center gap-2.5 group shrink-0"
          >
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
        </div>

        {/* Center: Clean Centered Nav Links (Image 1 layout) */}
        <nav className="hidden md:flex items-center justify-center gap-7">
          {NAV_LINKS.map((item) => {
            const active =
              !item.href.includes("#") &&
              (item.href === "/" ? pathname === "/" : pathname.startsWith(item.href));
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`text-[13px] font-medium whitespace-nowrap transition-colors ${
                  active
                    ? "text-[#141413]"
                    : "text-[#66645E] hover:text-[#141413]"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>

        {/* Right: Actions + Mobile Toggle */}
        <div className="flex items-center justify-end gap-3">
          {!isLanding && configured !== null && (
            <span className="hidden lg:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border border-[#E5E3DD] bg-white font-mono text-[10px] uppercase tracking-wider text-[#66645E]">
              <span className="h-1.5 w-1.5 rounded-full bg-[#16A34A]" />
              {configured}/8 Subnets Ready
            </span>
          )}

          {isLanding && (
            <Link
              href="/verify"
              className="hidden sm:inline-block text-[13px] font-medium text-[#3D3B37] hover:text-[#141413] transition-colors"
            >
              Verify
            </Link>
          )}

          <Link
            href="/workbench"
            onClick={() => setMobileOpen(false)}
            className="btn-primary group !py-2 !px-3.5 sm:!px-4 !text-xs !rounded-full whitespace-nowrap"
          >
            <span className="hidden sm:inline">Open Workbench</span>
            <span className="sm:hidden">Workbench</span>
            <ArrowRight className="h-3.5 w-3.5 transition-transform duration-200 group-hover:translate-x-0.5" />
          </Link>

          <button
            type="button"
            onClick={() => setMobileOpen((prev) => !prev)}
            aria-label={mobileOpen ? "Close navigation menu" : "Open navigation menu"}
            aria-expanded={mobileOpen}
            className="md:hidden inline-flex items-center justify-center h-9 w-9 rounded-md border border-[#D8D5CD] bg-white text-[#141413] hover:bg-[#ECEAE4] transition-colors"
          >
            {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>
      </div>

      {/* Mobile Navigation Drawer */}
      {mobileOpen && (
        <nav className="md:hidden border-t border-[#E5E3DD] bg-[#F5F4F1] px-5 py-3 space-y-1">
          {NAV_LINKS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              onClick={() => setMobileOpen(false)}
              className="block py-2.5 px-3 rounded-md text-sm font-medium text-[#3D3B37] hover:bg-white hover:text-[#141413] transition-colors"
            >
              {item.label}
            </Link>
          ))}
        </nav>
      )}
    </header>
  );
}
