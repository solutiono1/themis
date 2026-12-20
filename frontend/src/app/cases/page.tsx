"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Lock, ArrowRight, RefreshCw, Trash2 } from "lucide-react";
import { deleteCase, listCases } from "@/lib/api";
import type { CaseSummary } from "@/lib/types";
import { VerdictBadge } from "@/components/VerdictBadge";

export default function CasesPage() {
  const [cases, setCases] = useState<CaseSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  async function refresh() {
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

  async function handleDelete(caseId: string) {
    setDeletingId(caseId);
    setError(null);
    try {
      await deleteCase(caseId);
      setCases((prev) => prev.filter((c) => c.case_id !== caseId));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete case.");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
            Tamper-Evident Archive · SQLite + ML-KEM Vault
          </p>
          <h1 className="font-editorial text-4xl text-[#141413] mt-1">PQ-Sealed Case Ledger</h1>
        </div>

        <button
          type="button"
          onClick={refresh}
          className="btn-secondary !py-2 !px-3.5 !text-xs self-start"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="rounded-xl bg-[#FEF2F2] border border-[#FECACA] p-4 text-sm text-[#991B1B]">
          {error}
        </div>
      )}

      <div className="rounded-xl bg-white border border-[#E5E3DD] overflow-hidden">
        {loading ? (
          <div className="p-10 text-center text-xs font-mono text-[#8C8980]">
            Loading sealed dossiers...
          </div>
        ) : cases.length === 0 ? (
          <div className="p-12 text-center space-y-4">
            <p className="text-sm text-[#66645E]">No sealed dossiers in the ledger yet.</p>
            <Link href="/workbench" className="btn-primary">
              Run Your First Audit
            </Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-[#E5E3DD] text-[10px] font-mono uppercase tracking-wider text-[#8C8980] bg-[#F8F7F4]">
                  <th className="py-3 px-4">Case ID</th>
                  <th className="py-3 px-4">Workflow &amp; Subject</th>
                  <th className="py-3 px-4">Risk</th>
                  <th className="py-3 px-4">Verdict</th>
                  <th className="py-3 px-4">SHA-256</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E5E3DD] text-sm">
                {cases.map((c) => (
                  <tr key={c.case_id} className="hover:bg-[#F8F7F4]/80 transition-colors">
                    <td className="py-3.5 px-4 font-mono text-xs font-semibold text-[#9A5B1A] whitespace-nowrap">
                      {c.case_id}
                    </td>
                    <td className="py-3.5 px-4">
                      <div className="font-medium text-[#141413]">{c.title}</div>
                      <div className="flex items-center gap-2 mt-0.5 text-[10px] font-mono text-[#8C8980]">
                        <span>
                          {c.workflow === "shipment_audit" ? "PRE-SHIPMENT" : "CARGO CLAIM"}
                        </span>
                        {c.has_vault_envelope && (
                          <span className="inline-flex items-center gap-1 text-[#15803D]">
                            <Lock className="h-3 w-3" /> ML-KEM Vault
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="py-3.5 px-4 font-mono font-semibold tabular-nums">
                      <span
                        className={
                          c.risk_score >= 60
                            ? "text-[#DC2626]"
                            : c.risk_score >= 35
                              ? "text-[#D97706]"
                              : "text-[#16A34A]"
                        }
                      >
                        {c.risk_score}/100
                      </span>
                    </td>
                    <td className="py-3.5 px-4">
                      <VerdictBadge verdict={c.verdict} />
                    </td>
                    <td className="py-3.5 px-4 font-mono text-xs text-[#66645E]">
                      {c.payload_sha256.slice(0, 14)}...
                    </td>
                    <td className="py-3.5 px-4 text-right whitespace-nowrap">
                      <div className="inline-flex items-center gap-3">
                        <Link
                          href={`/cases/${c.case_id}`}
                          className="inline-flex items-center gap-1 text-xs font-medium text-[#141413] hover:text-[#9A5B1A]"
                        >
                          Dossier <ArrowRight className="h-3.5 w-3.5" />
                        </Link>
                        <button
                          type="button"
                          disabled={deletingId === c.case_id}
                          onClick={() => handleDelete(c.case_id)}
                          title="Permanently delete dossier and media fingerprints"
                          className="text-[#8C8980] hover:text-[#DC2626] transition-colors disabled:opacity-40"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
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
