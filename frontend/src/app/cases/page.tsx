"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { FolderClock, Lock, ArrowRight, RefreshCw } from "lucide-react";
import { listCases } from "@/lib/api";
import type { CaseSummary } from "@/lib/types";
import { VerdictBadge } from "@/components/VerdictBadge";

export default function CasesPage() {
  const [cases, setCases] = useState<CaseSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const data = await listCases(50);
      setCases(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load cases.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let active = true;
    listCases(50)
      .then((data) => {
        if (active) setCases(data);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : "Unable to load cases.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-mono text-sky-300 uppercase tracking-wider">
            <FolderClock className="h-3.5 w-3.5" />
            <span>Tamper-Evident Audit Archive</span>
          </div>
          <h1 className="text-2xl font-semibold text-slate-50 mt-1">PQ-Sealed Case Ledger</h1>
          <p className="text-sm text-slate-400">
            Every adjudicated shipment and cargo claim stored with its canonical SHA-256 digest and
            optional ML-KEM-768 vault envelope.
          </p>
        </div>

        <button
          type="button"
          onClick={load}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg text-xs font-medium bg-[#111827] hover:bg-slate-800 text-slate-200 border border-slate-700 self-start"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="rounded-xl bg-rose-500/10 border border-rose-500/30 p-4 text-sm text-rose-200">
          {error}
        </div>
      )}

      <div className="rounded-2xl bg-[#111827] border border-slate-800/90 overflow-hidden">
        {loading ? (
          <div className="p-8 text-center text-sm text-slate-400 font-mono">
            Loading sealed dossiers...
          </div>
        ) : cases.length === 0 ? (
          <div className="p-10 text-center space-y-3">
            <p className="text-sm text-slate-300">No dossiers sealed yet.</p>
            <Link
              href="/"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-semibold bg-sky-500 text-slate-950 hover:bg-sky-400"
            >
              Run Your First Audit in Workbench
            </Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-[11px] font-mono uppercase text-slate-400 bg-[#0B0F17]/60">
                  <th className="py-3 px-4">Case ID</th>
                  <th className="py-3 px-4">Workflow & Subject</th>
                  <th className="py-3 px-4">Risk</th>
                  <th className="py-3 px-4">Verdict</th>
                  <th className="py-3 px-4">SHA-256 Digest</th>
                  <th className="py-3 px-4 text-right">Inspect</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 text-sm">
                {cases.map((c) => (
                  <tr key={c.case_id} className="hover:bg-slate-800/30 transition-colors">
                    <td className="py-3.5 px-4 font-mono text-xs text-sky-300 whitespace-nowrap">
                      {c.case_id}
                    </td>
                    <td className="py-3.5 px-4">
                      <div className="font-medium text-slate-100">{c.title}</div>
                      <div className="flex items-center gap-2 mt-0.5 text-[11px] font-mono text-slate-400">
                        <span>
                          {c.workflow === "shipment_audit" ? "PRE-SHIPMENT" : "CARGO CLAIM"}
                        </span>
                        {c.has_vault_envelope && (
                          <span className="inline-flex items-center gap-1 text-emerald-300">
                            <Lock className="h-3 w-3" /> ML-KEM Vault
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="py-3.5 px-4 font-mono font-semibold tabular-nums">
                      <span
                        className={
                          c.risk_score >= 60
                            ? "text-rose-400"
                            : c.risk_score >= 35
                              ? "text-amber-300"
                              : "text-emerald-400"
                        }
                      >
                        {c.risk_score}/100
                      </span>
                    </td>
                    <td className="py-3.5 px-4">
                      <VerdictBadge verdict={c.verdict} />
                    </td>
                    <td className="py-3.5 px-4 font-mono text-xs text-slate-400">
                      {c.payload_sha256.slice(0, 16)}...
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <Link
                        href={`/cases/${c.case_id}`}
                        className="inline-flex items-center gap-1 text-xs font-medium text-sky-300 hover:text-sky-200"
                      >
                        Dossier <ArrowRight className="h-3.5 w-3.5" />
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
