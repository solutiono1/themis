"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  ArrowLeft,
  Download,
  FileText,
  ShieldCheck,
  Lock,
  Blocks,
  AlertTriangle,
  Copy,
  Check,
  Fingerprint,
} from "lucide-react";
import { getCase } from "@/lib/api";
import { downloadExecutivePdfCertificate } from "@/lib/pdfCertificate";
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
      <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="rounded-xl bg-white border border-[#E5E3DD] p-10 text-center font-mono text-xs text-[#8C8980]">
          Loading forensic dossier {caseId}...
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="rounded-xl bg-[#FEF2F2] border border-[#FECACA] p-6 space-y-3">
          <p className="text-sm text-[#991B1B]">{error || "Dossier not found."}</p>
          <Link href="/cases" className="font-mono text-xs text-[#141413] underline">
            ← Return to Case Ledger
          </Link>
        </div>
      </div>
    );
  }

  const { dossier, vault_envelope: vault } = data;
  const forensics = dossier.artifact_forensics;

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
    <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <Link
          href="/cases"
          className="inline-flex items-center gap-1.5 font-mono text-xs text-[#66645E] hover:text-[#141413]"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Case Ledger
        </Link>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => downloadExecutivePdfCertificate(data)}
            className="btn-secondary !py-1.5 !px-3 !text-xs"
          >
            <FileText className="h-3.5 w-3.5" />
            Export PDF Certificate
          </button>
          <button
            type="button"
            onClick={handleDownload}
            className="btn-secondary !py-1.5 !px-3 !text-xs"
          >
            <Download className="h-3.5 w-3.5" />
            Download PQ JSON
          </button>
          <Link
            href="/verify"
            onClick={() =>
              sessionStorage.setItem("themis_verify_dossier", JSON.stringify(dossier, null, 2))
            }
            className="btn-primary !py-1.5 !px-3 !text-xs"
          >
            <ShieldCheck className="h-3.5 w-3.5" />
            Verify Offline
          </Link>
        </div>
      </div>

      {/* Executive Summary */}
      <section className="rounded-xl bg-white border border-[#E5E3DD] p-6 space-y-5">
        <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
          <div className="space-y-1.5">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="font-mono text-xs font-semibold text-[#9A5B1A]">
                {dossier.case_id}
              </span>
              <span className="text-[#D8D5CD]">·</span>
              <span className="font-mono text-[11px] text-[#66645E]">
                {dossier.workflow === "shipment_audit"
                  ? "PRE-SHIPMENT GATE"
                  : "CARGO CLAIM GATE"}
              </span>
              <VerdictBadge verdict={dossier.verdict} />
            </div>
            <h1 className="font-editorial text-3xl sm:text-4xl text-[#141413]">{dossier.title}</h1>
            <p className="font-mono text-[11px] text-[#8C8980]">
              Sealed {dossier.created_at} · {dossier.signature.algorithm} (
              {dossier.signature.nist_standard})
            </p>
          </div>

          <div className="text-left md:text-right">
            <div className="font-mono text-[10px] text-[#8C8980] uppercase">Composite Risk</div>
            <div
              className={`font-editorial text-5xl tabular-nums ${
                dossier.risk_score >= 60
                  ? "text-[#DC2626]"
                  : dossier.risk_score >= 35
                    ? "text-[#D97706]"
                    : "text-[#16A34A]"
              }`}
            >
              {dossier.risk_score}
              <span className="text-base text-[#8C8980]">/100</span>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 pt-4 border-t border-[#E5E3DD]">
          <div className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3.5">
            <div className="font-mono text-[10px] text-[#8C8980]">EXPOSURE</div>
            <div className="text-lg font-mono font-semibold text-[#141413] mt-0.5 tabular-nums">
              ${dossier.exposure_usd.toLocaleString()}
            </div>
          </div>
          <div className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3.5">
            <div className="font-mono text-[10px] text-[#8C8980]">BITTENSOR SAVINGS</div>
            <div className="text-lg font-mono font-semibold text-[#15803D] mt-0.5 tabular-nums">
              {dossier.telemetry.savings_pct}% (${dossier.telemetry.savings_usd.toFixed(2)})
            </div>
          </div>
          <div className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3.5">
            <div className="font-mono text-[10px] text-[#8C8980] flex items-center gap-1">
              <Blocks className="h-3 w-3 text-[#9A5B1A]" />
              FINNEY ANCHOR
            </div>
            <div className="text-base font-mono font-semibold text-[#141413] mt-0.5 tabular-nums">
              {dossier.bittensor_anchor?.block_number
                ? `#${dossier.bittensor_anchor.block_number.toLocaleString()}`
                : "Local UTC"}
            </div>
          </div>
          <div className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3.5">
            <div className="font-mono text-[10px] text-[#8C8980] flex items-center gap-1">
              <Lock className="h-3 w-3 text-[#16A34A]" />
              VAULT ENCRYPTION
            </div>
            <div className="text-sm font-mono font-semibold text-[#15803D] mt-1">
              {dossier.privacy_controls.vault_encrypted
                ? `${dossier.privacy_controls.vault_kem} Sealed`
                : "Metadata Only"}
            </div>
          </div>
        </div>
      </section>

      {/* Tabs */}
      <div className="flex items-center gap-2 border-b border-[#E5E3DD] pb-2 overflow-x-auto">
        {(
          [
            ["trace", `Subnet Trace (${dossier.subnet_trace.length})`],
            ["flags", `Flags & Forensics (${dossier.flags.length})`],
            ["crypto", "PQC Seal & Vault"],
            ["raw", "Raw JSON"],
          ] as [TabId, string][]
        ).map(([id, label]) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={`px-3.5 py-2 rounded-md text-xs font-mono font-medium whitespace-nowrap transition-colors ${
              tab === id
                ? "bg-[#141413] text-white"
                : "text-[#66645E] hover:text-[#141413] hover:bg-[#ECEAE4]"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === "trace" && <SubnetTraceGrid trace={dossier.subnet_trace} />}

      {tab === "flags" && (
        <div className="space-y-4">
          <div className="rounded-xl bg-white border border-[#E5E3DD] p-5 space-y-3">
            <h2 className="font-mono text-[11px] uppercase tracking-wider text-[#8C8980]">
              Adjudicated Risk Signals
            </h2>
            {dossier.flags.length === 0 ? (
              <p className="text-sm text-[#15803D]">
                No risk flags raised across any Bittensor subnet or local forensic check.
              </p>
            ) : (
              <div className="space-y-2">
                {dossier.flags.map((flag, i) => (
                  <div
                    key={i}
                    className="flex items-start gap-2.5 text-sm text-[#991B1B] bg-[#FEF2F2] border border-[#FECACA] rounded-lg px-3.5 py-2.5"
                  >
                    <AlertTriangle className="h-4 w-4 text-[#DC2626] shrink-0 mt-0.5" />
                    <span>{flag}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {forensics && forensics.files_inspected > 0 && (
            <div className="rounded-xl bg-white border border-[#E5E3DD] p-5 space-y-3">
              <div className="flex items-center gap-2 font-mono text-[11px] uppercase tracking-wider text-[#8C8980]">
                <Fingerprint className="h-3.5 w-3.5 text-[#9A5B1A]" />
                <span>Artifact Forensics ({forensics.files_inspected} file(s) inspected)</span>
              </div>
              <pre className="text-xs font-mono text-[#3D3B37] bg-[#F8F7F4] border border-[#E5E3DD] rounded-lg p-3.5 overflow-x-auto">
                {JSON.stringify(forensics, null, 2)}
              </pre>
            </div>
          )}
        </div>
      )}

      {tab === "crypto" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="rounded-xl bg-white border border-[#E5E3DD] p-5 space-y-3">
            <h2 className="font-mono text-[11px] uppercase tracking-wider text-[#15803D]">
              Hybrid Signature ({dossier.signature.algorithm} · {dossier.signature.nist_standard})
            </h2>
            <div className="space-y-2.5 text-xs font-mono">
              <div>
                <div className="text-[#8C8980]">Canonical SHA-256 Digest</div>
                <div className="p-2.5 mt-1 rounded bg-[#F8F7F4] border border-[#E5E3DD] break-all text-[#141413]">
                  {dossier.signature.payload_sha256}
                </div>
              </div>
              <div>
                <div className="text-[#8C8980]">Ed25519 Signature (Base64)</div>
                <div className="p-2.5 mt-1 rounded bg-[#F8F7F4] border border-[#E5E3DD] break-all text-[#3D3B37]">
                  {dossier.signature.ed25519_sig_b64}
                </div>
              </div>
              <div>
                <div className="text-[#8C8980]">
                  NIST ML-DSA-65 Signature ({dossier.signature.ml_dsa_65_sig_b64.length} chars)
                </div>
                <div className="p-2.5 mt-1 rounded bg-[#F8F7F4] border border-[#E5E3DD] break-all text-[#15803D] max-h-32 overflow-y-auto">
                  {dossier.signature.ml_dsa_65_sig_b64.slice(0, 420)}...
                </div>
              </div>
            </div>
          </div>

          <div className="rounded-xl bg-white border border-[#E5E3DD] p-5 space-y-3">
            <h2 className="font-mono text-[11px] uppercase tracking-wider text-[#9A5B1A]">
              Post-Quantum Evidence Vault (NIST FIPS-203)
            </h2>
            {vault ? (
              <div className="space-y-2.5 text-xs font-mono">
                <div className="flex items-center justify-between p-2.5 rounded bg-[#F8F7F4] border border-[#E5E3DD]">
                  <span className="text-[#8C8980]">KEM / AEAD</span>
                  <span className="text-[#15803D] font-semibold">
                    {vault.kem_algorithm} + {vault.aead_algorithm}
                  </span>
                </div>
                <div>
                  <div className="text-[#8C8980]">ML-KEM-768 Ciphertext</div>
                  <div className="p-2.5 mt-1 rounded bg-[#F8F7F4] border border-[#E5E3DD] break-all text-[#3D3B37] max-h-28 overflow-y-auto">
                    {vault.kem_ciphertext_b64.slice(0, 320)}...
                  </div>
                </div>
                <div>
                  <div className="text-[#8C8980]">AES-256-GCM Encrypted Payload</div>
                  <div className="p-2.5 mt-1 rounded bg-[#F8F7F4] border border-[#E5E3DD] break-all text-[#66645E] max-h-28 overflow-y-auto">
                    {vault.ciphertext_b64.slice(0, 260)}...
                  </div>
                </div>
              </div>
            ) : (
              <p className="text-xs text-[#66645E]">Vault encryption was disabled for this audit.</p>
            )}
          </div>
        </div>
      )}

      {tab === "raw" && (
        <div className="rounded-xl bg-white border border-[#E5E3DD] p-5 space-y-3">
          <div className="flex items-center justify-between">
            <span className="font-mono text-xs text-[#8C8980]">Signed Dossier Payload</span>
            <button
              type="button"
              onClick={handleCopyJson}
              className="btn-secondary !py-1 !px-2.5 !text-xs"
            >
              {copied ? (
                <Check className="h-3.5 w-3.5 text-[#16A34A]" />
              ) : (
                <Copy className="h-3.5 w-3.5" />
              )}
              {copied ? "Copied" : "Copy JSON"}
            </button>
          </div>
          <pre className="text-xs font-mono text-[#3D3B37] bg-[#F8F7F4] border border-[#E5E3DD] rounded-lg p-4 overflow-x-auto max-h-[540px]">
            {JSON.stringify(dossier, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
