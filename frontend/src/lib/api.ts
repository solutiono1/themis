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

export function getWorkspaceId(): string {
  if (typeof window === "undefined") return "default";
  try {
    let existing = window.localStorage.getItem(WORKSPACE_STORAGE_KEY);
    if (!existing) {
      const rand =
        typeof crypto !== "undefined" && typeof crypto.randomUUID === "function"
          ? crypto.randomUUID().replace(/-/g, "").slice(0, 16)
          : Math.random().toString(36).slice(2, 14);
      existing = `ws_${rand}`;
      window.localStorage.setItem(WORKSPACE_STORAGE_KEY, existing);
    }
    return existing;
  } catch {
    return "default";
  }
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const workspaceId = getWorkspaceId();
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-Themis-Workspace": workspaceId,
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const err = (await res.json()) as { detail?: string };
      if (err?.detail) detail = err.detail;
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
