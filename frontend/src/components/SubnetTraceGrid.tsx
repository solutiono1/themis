"use client";

import { useState } from "react";
import { ChevronDown, ChevronRight, Lock, AlertTriangle } from "lucide-react";
import type { SubnetResult } from "@/lib/types";
import { ModeBadge } from "./VerdictBadge";

const TEE_SUBNETS = new Set(["SN114", "SN28", "SN4", "SN64"]);

export function SubnetTraceGrid({ trace }: { trace: SubnetResult[] }) {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
      {trace.map((item) => {
        const isExpanded = expandedId === item.subnet_id;
        const riskPct = Math.round(item.risk_signal * 100);
        const barColor =
          riskPct >= 70 ? "bg-rose-500" : riskPct >= 35 ? "bg-amber-400" : "bg-emerald-400";
        const isTee = TEE_SUBNETS.has(item.subnet_id);

        return (
          <div
            key={item.subnet_id}
            className="rounded-xl bg-[#111827] border border-slate-800/90 p-4 flex flex-col gap-3 hover:border-slate-700 transition-colors"
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="font-mono text-xs font-semibold px-2 py-0.5 rounded bg-slate-800 text-sky-300 border border-slate-700">
                    {item.subnet_id}
                  </span>
                  <span className="text-sm font-semibold text-slate-100">
                    {item.subnet_name}
                  </span>
                  {isTee && (
                    <span className="inline-flex items-center gap-1 text-[10px] font-mono px-1.5 py-0.5 rounded bg-sky-500/10 text-sky-300 border border-sky-500/20">
                      <Lock className="h-2.5 w-2.5" />
                      TEE
                    </span>
                  )}
                </div>
                <p className="text-xs text-slate-400 mt-1">{item.role}</p>
              </div>
              <ModeBadge mode={item.mode} status={item.status} />
            </div>

            <p className="text-xs text-slate-200 leading-relaxed">{item.summary}</p>

            {item.flags.length > 0 && (
              <div className="space-y-1">
                {item.flags.map((flag, idx) => (
                  <div
                    key={idx}
                    className="flex items-start gap-1.5 text-xs text-rose-300 bg-rose-500/10 border border-rose-500/20 rounded-md px-2.5 py-1.5"
                  >
                    <AlertTriangle className="h-3.5 w-3.5 shrink-0 mt-0.5" />
                    <span>{flag}</span>
                  </div>
                ))}
              </div>
            )}

            <div className="space-y-1.5 pt-1">
              <div className="flex items-center justify-between text-[11px] font-mono text-slate-400 tabular-nums">
                <span>Risk Signal: {riskPct}/100</span>
                <span>
                  {item.latency_ms}ms · ${item.estimated_usd_cost.toFixed(3)} (vs $
                  {item.web2_baseline_usd_cost.toFixed(2)})
                </span>
              </div>
              <div className="h-1.5 w-full rounded-full bg-slate-800 overflow-hidden">
                <div
                  className={`h-full rounded-full ${barColor} transition-all`}
                  style={{ width: `${Math.max(4, riskPct)}%` }}
                />
              </div>
            </div>

            <button
              type="button"
              onClick={() => setExpandedId(isExpanded ? null : item.subnet_id)}
              className="flex items-center justify-between text-[11px] font-mono text-slate-400 hover:text-slate-200 pt-1 border-t border-slate-800/80"
            >
              <span className="truncate">Digest: {item.raw_digest.slice(0, 18)}...</span>
              <span className="inline-flex items-center gap-1 shrink-0">
                {isExpanded ? (
                  <>
                    Hide details <ChevronDown className="h-3.5 w-3.5" />
                  </>
                ) : (
                  <>
                    Inspect trace <ChevronRight className="h-3.5 w-3.5" />
                  </>
                )}
              </span>
            </button>

            {isExpanded && (
              <pre className="text-[11px] font-mono text-slate-300 bg-[#0B0F17] border border-slate-800 rounded-lg p-2.5 overflow-x-auto max-h-48">
                {JSON.stringify(item.findings, null, 2)}
              </pre>
            )}
          </div>
        );
      })}
    </div>
  );
}
