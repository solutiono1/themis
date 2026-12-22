import { getSupabaseClient } from "./supabase";
import type {
  AuditResponse,
  CaseSummary,
  ClaimAuditInput,
  DemoScenario,
  HealthResponse,
  ShipmentAuditInput,
  VerifyResponse,
} from "./types";

export const API_BASE =
  process.env.NEXT_PUBLIC_THEMIS_API_URL?.replace(/\/$/, "") || "http://127.0.0.1:8000";

const WORKSPACE_STORAGE_KEY = "themis_workspace_id";
const GUEST_WORKSPACE = /^ws_[A-Za-z0-9_-]{16,61}$/;

/** Used only when browser storage is blocked, so the guest keeps one workspace per page load. */
let memoryWorkspaceId: string | null = null;

function newGuestWorkspaceId(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  return `ws_${Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("")}`;
}

function getGuestWorkspaceId(): string {
  try {
    const existing = window.localStorage.getItem(WORKSPACE_STORAGE_KEY);
    if (existing && GUEST_WORKSPACE.test(existing)) return existing;
    const created = newGuestWorkspaceId();
    window.localStorage.setItem(WORKSPACE_STORAGE_KEY, created);
    return created;
  } catch {
    memoryWorkspaceId ??= newGuestWorkspaceId();
    return memoryWorkspaceId;
  }
}

/** Signed-in users prove who they are with their access token; guests send their random ID. */
async function workspaceHeaders(): Promise<Record<string, string>> {
  const session = (await getSupabaseClient()?.auth.getSession())?.data.session;
  return session
    ? { Authorization: `Bearer ${session.access_token}` }
    : { "X-Themis-Workspace": getGuestWorkspaceId() };
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const identity = await workspaceHeaders();
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...identity,
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const err = (await res.json()) as {
        detail?: string | { loc?: (string | number)[]; msg?: string }[];
      };
      if (typeof err?.detail === "string") {
        detail = err.detail;
      } else if (err?.detail?.length) {
        const [first] = err.detail;
        detail = `${first.loc?.slice(1).join(".") ?? "Input"}: ${first.msg ?? "invalid"}`;
      }
    } catch {
      // ignore non-JSON error body
    }
    throw new Error(detail);
  }
  return (await res.json()) as T;
}

export function getHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>("/health");
}

export function listDemos(): Promise<{ demos: DemoScenario[] }> {
  return requestJson<{ demos: DemoScenario[] }>("/api/v1/demos");
}

export function runDemo(scenarioId: string): Promise<AuditResponse> {
  return requestJson<AuditResponse>(`/api/v1/demos/${encodeURIComponent(scenarioId)}/run`, {
    method: "POST",
  });
}

export function auditShipment(payload: ShipmentAuditInput): Promise<AuditResponse> {
  return requestJson<AuditResponse>("/api/v1/audit/shipment", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function auditClaim(payload: ClaimAuditInput): Promise<AuditResponse> {
  return requestJson<AuditResponse>("/api/v1/audit/claim", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function listCases(limit = 30): Promise<CaseSummary[]> {
  return requestJson<CaseSummary[]>(`/api/v1/cases?limit=${limit}`);
}

export function getCase(caseId: string): Promise<AuditResponse> {
  return requestJson<AuditResponse>(`/api/v1/cases/${encodeURIComponent(caseId)}`);
}

export function deleteCase(caseId: string): Promise<{ deleted: boolean; case_id: string }> {
  return requestJson<{ deleted: boolean; case_id: string }>(
    `/api/v1/cases/${encodeURIComponent(caseId)}`,
    { method: "DELETE" },
  );
}

export function verifyOnServer(dossier: Record<string, unknown>): Promise<VerifyResponse> {
  return requestJson<VerifyResponse>("/api/v1/verify", {
    method: "POST",
    body: JSON.stringify({ dossier }),
  });
}

export interface BatchManifestRow {
  row_number: number;
  case_ref: string;
  supplier_name: string;
  supplier_domain: string;
  origin_country: string;
  origin_port: string;
  destination_port: string;
  hs_code: string;
  description: string;
  declared_value_usd: number;
  risk_score: number;
  verdict: "APPROVE" | "HOLD_FOR_REVIEW" | "REJECT" | "ESCALATE_SIU";
  flags: string[];
}

export interface BatchManifestResult {
  total_rows: number;
  reject_count: number;
  hold_count: number;
  approve_count: number;
  total_exposure_usd: number;
  flagged_exposure_usd: number;
  rows: BatchManifestRow[];
}

export function screenBatchCsv(csvText: string): Promise<BatchManifestResult> {
  return requestJson<BatchManifestResult>("/api/v1/audit/batch-csv", {
    method: "POST",
    body: JSON.stringify({ csv_text: csvText }),
  });
}
