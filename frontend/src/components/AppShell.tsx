"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import {
  LayoutDashboard,
  FolderKanban,
  ShieldCheck,
  ArrowLeft,
  Menu,
  X,
} from "lucide-react";
import { getHealth } from "@/lib/api";
import type { HealthResponse } from "@/lib/types";
import { Navbar } from "./Navbar";
import { Footer } from "./Footer";
import { WorkspaceAuthControl } from "./WorkspaceAuthControl";

const APP_ROUTES = ["/workbench", "/cases", "/verify"];

const SIDEBAR_ITEMS = [
  { href: "/workbench", label: "Workbench", icon: LayoutDashboard },
  { href: "/cases", label: "Case Ledger", icon: FolderKanban },
  { href: "/verify", label: "PQC Verifier", icon: ShieldCheck },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isAppRoute = APP_ROUTES.some(
    (route) => pathname === route || pathname.startsWith(`${route}/`),
  );

  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    if (!isAppRoute) return;
    let active = true;
    getHealth()
      .then((res) => {
        if (active) setHealth(res);
      })
      .catch(() => {
        // Backend status is optional
      });
    return () => {
      active = false;
    };
  }, [isAppRoute]);

  if (!isAppRoute) {
    return (
      <>
        <Navbar />
        <main className="flex-1 w-full min-w-0">{children}</main>
        <Footer />
      </>
    );
  }

  const configured = health
    ? Object.values(health.subnets_live_configured).filter(Boolean).length
    : null;

  return (
    <div className="min-h-screen w-full flex flex-col lg:flex-row bg-[#F5F4F1]">
      {/* Mobile Top Header (< lg) */}
      <header className="lg:hidden sticky top-0 z-40 h-14 w-full bg-white/95 backdrop-blur-md border-b border-[#E5E3DD] px-4 flex items-center justify-between">
        <Link
          href="/"
          onClick={() => setMobileOpen(false)}
          className="flex items-center gap-2.5 shrink-0"
        >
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

        <div className="flex items-center gap-2.5">
          {configured !== null && (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border border-[#E5E3DD] bg-[#F8F7F4] font-mono text-[10px] uppercase tracking-wider text-[#66645E]">
              <span className="h-1.5 w-1.5 rounded-full bg-[#16A34A]" />
              {configured}/8
            </span>
          )}
          <button
            type="button"
            onClick={() => setMobileOpen((prev) => !prev)}
            aria-label={mobileOpen ? "Close sidebar menu" : "Open sidebar menu"}
            aria-expanded={mobileOpen}
            className="inline-flex items-center justify-center h-9 w-9 rounded-md border border-[#E5E3DD] bg-white text-[#141413] hover:bg-[#F5F4F1] transition-colors"
          >
            {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>
      </header>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <nav className="lg:hidden border-b border-[#E5E3DD] bg-white px-4 py-3 space-y-1">
          {SIDEBAR_ITEMS.map(({ href, label, icon: Icon }) => {
            const active = pathname === href || pathname.startsWith(`${href}/`);
            return (
              <Link
                key={href}
                href={href}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  active
                    ? "bg-[#F5F4F1] text-[#141413]"
                    : "text-[#66645E] hover:bg-[#F8F7F4] hover:text-[#141413]"
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{label}</span>
              </Link>
            );
          })}
          <div className="pt-2 mt-2 border-t border-[#E5E3DD] space-y-2">
            <WorkspaceAuthControl />
            <Link
              href="/"
              onClick={() => setMobileOpen(false)}
              className="flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-mono text-[#66645E] hover:text-[#141413]"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              <span>Back to Landing</span>
            </Link>
          </div>
        </nav>
      )}

      {/* Desktop Soft-White Sidebar (lg+) */}
      <aside className="hidden lg:flex lg:flex-col lg:justify-between w-60 shrink-0 sticky top-0 h-screen bg-white/95 border-r border-[#E5E3DD] px-4 py-5">
        <div className="space-y-6">
          <Link href="/" className="flex items-center gap-2.5 px-2 group">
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

          <nav className="space-y-1">
            <div className="px-2 pb-1.5 font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
              Workspace
            </div>
            {SIDEBAR_ITEMS.map(({ href, label, icon: Icon }) => {
              const active = pathname === href || pathname.startsWith(`${href}/`);
              return (
                <Link
                  key={href}
                  href={href}
                  className={`flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-[13px] font-medium transition-colors ${
                    active
                      ? "bg-[#F5F4F1] text-[#141413] border border-[#E5E3DD]"
                      : "text-[#66645E] hover:bg-[#F8F7F4] hover:text-[#141413] border border-transparent"
                  }`}
                >
                  <Icon
                    className={`h-4 w-4 shrink-0 ${
                      active ? "text-[#141413]" : "text-[#8C8980]"
                    }`}
                  />
                  <span>{label}</span>
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="space-y-3 pt-4 border-t border-[#E5E3DD]">
          <WorkspaceAuthControl />

          {configured !== null && (
            <div className="flex items-center justify-between px-3 py-2 rounded-lg bg-[#F8F7F4] border border-[#E5E3DD]">
              <span className="inline-flex items-center gap-2 font-mono text-[10px] uppercase tracking-wider text-[#3D3B37]">
                <span className="h-1.5 w-1.5 rounded-full bg-[#16A34A]" />
                Subnets Ready
              </span>
              <span className="font-mono text-[11px] font-semibold text-[#141413]">
                {configured}/8
              </span>
            </div>
          )}

          <Link
            href="/"
            className="flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium text-[#66645E] hover:bg-[#F8F7F4] hover:text-[#141413] transition-colors"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            <span>Back to Home</span>
          </Link>
        </div>
      </aside>

      {/* Main App Content */}
      <main className="flex-1 min-w-0 w-full">{children}</main>
    </div>
  );
}
