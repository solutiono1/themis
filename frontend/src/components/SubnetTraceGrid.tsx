"use client";

import { useState } from "react";
import { ChevronDown, ChevronRight, Lock, AlertTriangle } from "lucide-react";
import type { SubnetResult } from "@/lib/types";
import { ModeBadge } from "./VerdictBadge";

const TEE_SUBNETS = new Set(["SN114", "SN28", "SN4", "SN64"]);

export function SubnetTraceGrid({ trace }: { trace: SubnetResult[] }) {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
      {trace.map((item) => {
        const isExpanded = expandedId === item.subnet_id;
        const riskPct = Math.round(item.risk_signal * 100);
        const barColor =
          riskPct >= 70 ? "bg-[#DC2626]" : riskPct >= 35 ? "bg-[#D97706]" : "bg-[#16A34A]";
        const isTee = TEE_SUBNETS.has(item.subnet_id);

        return (
          <div
            key={item.subnet_id}
            className="rounded-xl bg-white border border-[#E5E3DD] hover:border-[#C8C4BA] p-4 flex flex-col gap-3 transition-colors"
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="font-mono text-[11px] font-semibold px-2 py-0.5 rounded bg-[#F5F4F1] text-[#9A5B1A] border border-[#E5E3DD]">
                    {item.subnet_id}
                  </span>
                  <span className="text-sm font-semibold text-[#141413]">
                    {item.subnet_name}
                  </span>
                  {isTee && (
                    <span className="inline-flex items-center gap-1 text-[10px] font-mono px-1.5 py-0.5 rounded bg-[#F5F4F1] text-[#3D3B37] border border-[#E5E3DD]">
                      <Lock className="h-2.5 w-2.5 text-[#9A5B1A]" />
                      TEE
                    </span>
                  )}
                </div>
                <p className="text-xs text-[#66645E] mt-1">{item.role}</p>
              </div>
              <ModeBadge mode={item.mode} status={item.status} />
            </div>

            <p className="text-xs text-[#3D3B37] leading-relaxed">{item.summary}</p>

            {item.flags.length > 0 && (
              <div className="space-y-1.5">
                {item.flags.map((flag, idx) => (
                  <div
                    key={idx}
                    className="flex items-start gap-1.5 text-xs text-[#991B1B] bg-[#FEF2F2] border border-[#FECACA] rounded-md px-2.5 py-1.5"
                  >
                    <AlertTriangle className="h-3.5 w-3.5 shrink-0 mt-0.5 text-[#DC2626]" />
                    <span>{flag}</span>
                  </div>
                ))}
              </div>
            )}

            <div className="space-y-1.5 pt-1">
              <div className="flex items-center justify-between text-[11px] font-mono text-[#66645E] tabular-nums">
                <span>Risk: {riskPct}/100</span>
                <span>
                  {item.latency_ms}ms · ${item.estimated_usd_cost.toFixed(3)} (vs $
                  {item.web2_baseline_usd_cost.toFixed(2)})
                </span>
              </div>
              <div className="h-1.5 w-full rounded-full bg-[#ECEAE4] overflow-hidden">
                <div
                  className={`h-full rounded-full ${barColor} transition-all`}
                  style={{ width: `${Math.max(4, riskPct)}%` }}
                />
              </div>
            </div>

            <button
              type="button"
              onClick={() => setExpandedId(isExpanded ? null : item.subnet_id)}
              className="flex items-center justify-between text-[11px] font-mono text-[#8C8980] hover:text-[#141413] pt-2 border-t border-[#E5E3DD]"
            >
              <span className="truncate">Digest: {item.raw_digest.slice(0, 18)}...</span>
              <span className="inline-flex items-center gap-1 shrink-0">
                {isExpanded ? (
                  <>
                    Hide trace <ChevronDown className="h-3.5 w-3.5" />
                  </>
                ) : (
                  <>
                    Inspect trace <ChevronRight className="h-3.5 w-3.5" />
                  </>
                )}
              </span>
            </button>

            {isExpanded && (
              <pre className="text-[11px] font-mono text-[#3D3B37] bg-[#F8F7F4] border border-[#E5E3DD] rounded-lg p-3 overflow-x-auto max-h-48">
                {JSON.stringify(item.findings, null, 2)}
              </pre>
            )}
          </div>
        );
      })}
    </div>
  );
}
