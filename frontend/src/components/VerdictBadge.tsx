import type { ExecutionMode, VerdictType } from "@/lib/types";

const VERDICT_STYLES: Record<VerdictType, { label: string; cls: string }> = {
  APPROVE: {
    label: "APPROVE",
    cls: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40",
  },
  HOLD_FOR_REVIEW: {
    label: "HOLD FOR REVIEW",
    cls: "bg-amber-500/15 text-amber-300 border-amber-500/40",
  },
  ESCALATE_SIU: {
    label: "ESCALATE TO SIU",
    cls: "bg-rose-500/15 text-rose-300 border-rose-500/40",
  },
  REJECT: {
    label: "REJECT SHIPMENT",
    cls: "bg-rose-500/15 text-rose-300 border-rose-500/40",
  },
};

export function VerdictBadge({ verdict }: { verdict: VerdictType }) {
  const cfg = VERDICT_STYLES[verdict] ?? VERDICT_STYLES.HOLD_FOR_REVIEW;
  return (
    <span
      className={`inline-flex items-center px-2.5 py-1 rounded-md text-xs font-mono font-semibold tracking-wide border ${cfg.cls}`}
    >
      {cfg.label}
    </span>
  );
}

export function ModeBadge({ mode, status }: { mode: ExecutionMode; status?: string }) {
  if (mode === "live") {
    return (
      <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[11px] font-mono font-medium bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
        <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
        LIVE
      </span>
    );
  }
  return (
    <span
      title={status === "degraded" ? "Live upstream degraded; deterministic fallback active" : "Deterministic fallback"}
      className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[11px] font-mono font-medium bg-amber-500/10 text-amber-300 border border-amber-500/30"
    >
      <span className="h-1.5 w-1.5 rounded-full bg-amber-400" />
      {status === "degraded" ? "FALLBACK (DEGRADED)" : "FALLBACK"}
    </span>
  );
}
