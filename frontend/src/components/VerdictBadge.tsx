import type { ExecutionMode, VerdictType } from "@/lib/types";

const VERDICT_STYLES: Record<VerdictType, { label: string; cls: string }> = {
  APPROVE: {
    label: "APPROVE",
    cls: "bg-[#ECFDF3] text-[#15803D] border-[#BBF7D0]",
  },
  HOLD_FOR_REVIEW: {
    label: "HOLD FOR REVIEW",
    cls: "bg-[#FFFBEB] text-[#B45309] border-[#FDE68A]",
  },
  ESCALATE_SIU: {
    label: "ESCALATE TO SIU",
    cls: "bg-[#FEF2F2] text-[#B91C1C] border-[#FECACA]",
  },
  REJECT: {
    label: "REJECT SHIPMENT",
    cls: "bg-[#FEF2F2] text-[#B91C1C] border-[#FECACA]",
  },
};

export function VerdictBadge({ verdict }: { verdict: VerdictType }) {
  const cfg = VERDICT_STYLES[verdict] ?? VERDICT_STYLES.HOLD_FOR_REVIEW;
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded text-[11px] font-mono font-semibold tracking-wide border ${cfg.cls}`}
    >
      {cfg.label}
    </span>
  );
}

export function ModeBadge({ mode, status }: { mode: ExecutionMode; status?: string }) {
  if (mode === "live") {
    return (
      <span className="inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap px-2 py-0.5 rounded text-[10px] font-mono font-semibold bg-[#ECFDF3] text-[#15803D] border border-[#BBF7D0]">
        <span className="h-1.5 w-1.5 rounded-full bg-[#16A34A]" />
        LIVE
      </span>
    );
  }
  if (mode === "simulated") {
    return (
      <span
        title="Scripted result for this demo. No subnet was called."
        className="inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap px-2 py-0.5 rounded text-[10px] font-mono font-medium bg-[#F5F4F1] text-[#66645E] border border-[#D8D5CD]"
      >
        <span className="h-1.5 w-1.5 rounded-full bg-[#8C8980]" />
        SIMULATED
      </span>
    );
  }
  return (
    <span
      title={status === "degraded" ? "This subnet failed to answer, so its check was not done" : "This subnet was not called, so its check was not done"}
      className="inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap px-2 py-0.5 rounded text-[10px] font-mono font-medium bg-[#FFFBEB] text-[#B45309] border border-[#FDE68A]"
    >
      <span className="h-1.5 w-1.5 rounded-full bg-[#D97706]" />
      {status === "degraded" ? "FAILED" : "NOT RUN"}
    </span>
  );
}
