"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  ArrowLeft,
  Download,
  ShieldCheck,
  Lock,
  Blocks,
  AlertTriangle,
  Copy,
  Check,
} from "lucide-react";
import { getCase } from "@/lib/api";
import type { AuditResponse } from "@/lib/types";
import { SubnetTraceGrid } from "./SubnetTraceGrid";
import { VerdictBadge } from "./VerdictBadge";

type TabId = "trace" | "flags" | "crypto" | "raw";

export function DossierViewer({ caseId }: { caseId: string }) {
  const [data, setData] = useState<AuditResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<TabId>("trace");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    let active = true;
    getCase(caseId)
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Failed to load dossier.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [caseId]);

  if (loading) {
    return (
      <div className="rounded-2xl bg-[#111827] border border-slate-800 p-10 text-center font-mono text-sm text-slate-400">
        Loading forensic dossier {caseId}...
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-2xl bg-rose-500/10 border border-rose-500/30 p-6 space-y-3">
        <p className="text-sm text-rose-200">{error || "Dossier not found."}</p>
        <Link href="/cases" className="text-xs font-mono text-sky-300 hover:underline">
          ← Return to Case Ledger
        </Link>
      </div>
    );
  }

  const { dossier, vault_envelope: vault } = data;

  function handleDownload() {
    const blob = new Blob([JSON.stringify(dossier, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${dossier.case_id}-pq-dossier.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  async function handleCopyJson() {
    await navigator.clipboard.writeText(JSON.stringify(dossier, null, 2));
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-4">
        <Link
          href="/cases"
          className="inline-flex items-center gap-1.5 text-xs font-mono text-slate-400 hover:text-slate-100"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Case Ledger
        </Link>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleDownload}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-100 border border-slate-700"
          >
            <Download className="h-3.5 w-3.5" />
            Download PQ JSON
          </button>
          <Link
            href="/verify"
            onClick={() =>
              sessionStorage.setItem("themis_verify_dossier", JSON.stringify(dossier, null, 2))
            }
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-200 border border-emerald-500/30"
          >
            <ShieldCheck className="h-3.5 w-3.5" />
            Verify Offline in Browser
          </Link>
        </div>
      </div>

      {/* Executive Summary Banner */}
      <section className="rounded-2xl bg-[#111827] border border-slate-800/90 p-6 space-y-5">
        <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
          <div className="space-y-1.5">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-mono text-xs text-sky-300">{dossier.case_id}</span>
              <span className="text-slate-600">·</span>
              <span className="font-mono text-xs text-slate-400">
                {dossier.workflow === "shipment_audit"
                  ? "PRE-SHIPMENT & CUSTOMS GATE"
                  : "CARGO & DAMAGE CLAIM GATE"}
              </span>
              <VerdictBadge verdict={dossier.verdict} />
            </div>
            <h1 className="text-xl sm:text-2xl font-semibold text-slate-50">{dossier.title}</h1>
            <p className="text-xs font-mono text-slate-400">
              Sealed at {dossier.created_at} · Algorithm: {dossier.signature.algorithm} (
              {dossier.signature.nist_standard})
            </p>
          </div>

          <div className="text-left md:text-right">
            <div className="text-xs font-mono text-slate-400 uppercase">Composite Risk</div>
            <div
              className={`text-4xl font-mono font-bold tabular-nums ${
                dossier.risk_score >= 60
                  ? "text-rose-400"
                  : dossier.risk_score >= 35
                    ? "text-amber-300"
                    : "text-emerald-400"
              }`}
            >
              {dossier.risk_score}
              <span className="text-base text-slate-500 font-normal">/100</span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 pt-4 border-t border-slate-800/80">
          <div className="rounded-xl bg-[#0B0F17] border border-slate-800 p-3.5">
            <div className="text-[11px] font-mono text-slate-400">EXPOSURE / VALUE</div>
            <div className="text-lg font-mono font-semibold text-slate-100 mt-0.5 tabular-nums">
              ${dossier.exposure_usd.toLocaleString()}
            </div>
          </div>
          <div className="rounded-xl bg-[#0B0F17] border border-slate-800 p-3.5">
            <div className="text-[11px] font-mono text-slate-400">BITTENSOR SAVINGS</div>
            <div className="text-lg font-mono font-semibold text-sky-300 mt-0.5 tabular-nums">
              {dossier.telemetry.savings_pct}% (${dossier.telemetry.savings_usd.toFixed(2)})
            </div>
          </div>
          <div className="rounded-xl bg-[#0B0F17] border border-slate-800 p-3.5">
            <div className="text-[11px] font-mono text-slate-400 flex items-center gap-1">
              <Blocks className="h-3 w-3 text-sky-400" />
              FINNEY BLOCK ANCHOR
            </div>
            <div className="text-base font-mono font-semibold text-slate-100 mt-0.5 tabular-nums">
              {dossier.bittensor_anchor?.block_number
                ? `#${dossier.bittensor_anchor.block_number.toLocaleString()}`
                : "Offline UTC"}
            </div>
          </div>
          <div className="rounded-xl bg-[#0B0F17] border border-slate-800 p-3.5">
            <div className="text-[11px] font-mono text-slate-400 flex items-center gap-1">
              <Lock className="h-3 w-3 text-emerald-400" />
              PRIVACY & VAULT
            </div>
            <div className="text-sm font-mono font-semibold text-emerald-300 mt-1">
              {dossier.privacy_controls.vault_encrypted
                ? `${dossier.privacy_controls.vault_kem} Sealed`
                : "Metadata Only"}
            </div>
          </div>
        </div>
      </section>

      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-slate-800 pb-2 overflow-x-auto">
        {(
          [
            ["trace", `Subnet Trace (${dossier.subnet_trace.length})`],
            ["flags", `Risk Flags (${dossier.flags.length})`],
            ["crypto", "PQC Seal & ML-KEM Vault"],
            ["raw", "Raw Dossier JSON"],
          ] as [TabId, string][]
        ).map(([id, label]) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={`px-3.5 py-2 rounded-lg text-xs font-mono font-medium whitespace-nowrap transition-colors ${
              tab === id
                ? "bg-sky-500/15 text-sky-200 border border-sky-500/40"
                : "text-slate-400 hover:text-slate-200 hover:bg-slate-900"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {tab === "trace" && <SubnetTraceGrid trace={dossier.subnet_trace} />}

      {tab === "flags" && (
        <div className="rounded-2xl bg-[#111827] border border-slate-800/90 p-5 space-y-4">
          <h2 className="text-sm font-mono uppercase text-slate-300">Adjudicated Risk Signals</h2>
          {dossier.flags.length === 0 ? (
            <p className="text-sm text-emerald-300">
              No red flags raised across any of the 8 Bittensor subnets.
            </p>
          ) : (
            <div className="space-y-2">
              {dossier.flags.map((flag, i) => (
                <div
                  key={i}
                  className="flex items-start gap-2.5 text-sm text-rose-200 bg-rose-500/10 border border-rose-500/25 rounded-xl px-3.5 py-2.5"
                >
                  <AlertTriangle className="h-4 w-4 text-rose-400 shrink-0 mt-0.5" />
                  <span>{flag}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {tab === "crypto" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="rounded-2xl bg-[#111827] border border-slate-800/90 p-5 space-y-3">
            <h2 className="text-sm font-mono uppercase text-emerald-300">
              Hybrid Signature ({dossier.signature.algorithm} · {dossier.signature.nist_standard})
            </h2>
            <div className="space-y-2 text-xs font-mono">
              <div>
                <div className="text-slate-400">Canonical SHA-256 Digest</div>
                <div className="p-2 mt-1 rounded bg-[#0B0F17] border border-slate-800 break-all text-sky-300">
                  {dossier.signature.payload_sha256}
                </div>
              </div>
              <div>
                <div className="text-slate-400">Ed25519 Signature (Base64)</div>
                <div className="p-2 mt-1 rounded bg-[#0B0F17] border border-slate-800 break-all text-slate-300">
                  {dossier.signature.ed25519_sig_b64}
                </div>
              </div>
              <div>
                <div className="text-slate-400">
                  NIST ML-DSA-65 Post-Quantum Signature (Preview —{" "}
                  {dossier.signature.ml_dsa_65_sig_b64.length} chars)
                </div>
                <div className="p-2 mt-1 rounded bg-[#0B0F17] border border-slate-800 break-all text-emerald-300 max-h-32 overflow-y-auto">
                  {dossier.signature.ml_dsa_65_sig_b64.slice(0, 420)}...
                </div>
              </div>
            </div>
          </div>

          <div className="rounded-2xl bg-[#111827] border border-slate-800/90 p-5 space-y-3">
            <h2 className="text-sm font-mono uppercase text-sky-300">
              Post-Quantum Evidence Vault (NIST FIPS-203)
            </h2>
            {vault ? (
              <div className="space-y-2 text-xs font-mono">
                <div className="flex items-center justify-between p-2 rounded bg-[#0B0F17] border border-slate-800">
                  <span className="text-slate-400">KEM / AEAD</span>
                  <span className="text-emerald-300">
                    {vault.kem_algorithm} + {vault.aead_algorithm}
                  </span>
                </div>
                <div>
                  <div className="text-slate-400">ML-KEM-768 Ciphertext (Preview)</div>
                  <div className="p-2 mt-1 rounded bg-[#0B0F17] border border-slate-800 break-all text-slate-300 max-h-28 overflow-y-auto">
                    {vault.kem_ciphertext_b64.slice(0, 320)}...
                  </div>
                </div>
                <div>
                  <div className="text-slate-400">AES-256-GCM Encrypted Payload</div>
                  <div className="p-2 mt-1 rounded bg-[#0B0F17] border border-slate-800 break-all text-slate-400 max-h-28 overflow-y-auto">
                    {vault.ciphertext_b64.slice(0, 260)}...
                  </div>
                </div>
              </div>
            ) : (
              <p className="text-xs text-slate-400">
                Vault encryption was disabled for this audit.
              </p>
            )}
          </div>
        </div>
      )}

      {tab === "raw" && (
        <div className="rounded-2xl bg-[#111827] border border-slate-800/90 p-5 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono text-slate-400">Signed Dossier Payload</span>
            <button
              type="button"
              onClick={handleCopyJson}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-mono bg-slate-800 hover:bg-slate-700 text-slate-200"
            >
              {copied ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
              {copied ? "Copied" : "Copy JSON"}
            </button>
          </div>
          <pre className="text-xs font-mono text-slate-300 bg-[#0B0F17] border border-slate-800 rounded-xl p-4 overflow-x-auto max-h-[540px]">
            {JSON.stringify(dossier, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
