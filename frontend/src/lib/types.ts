export type WorkflowType = "shipment_audit" | "claim_audit";
export type VerdictType = "APPROVE" | "HOLD_FOR_REVIEW" | "ESCALATE_SIU" | "REJECT";
export type ExecutionMode = "live" | "fallback" | "simulated";
export type SubnetStatus = "ok" | "degraded" | "skipped";
export type AttachmentRole =
  | "invoice"
  | "bill_of_lading"
  | "damage_photo"
  | "inspection_photo"
  | "policy"
  | "other";

export interface AttachmentInput {
  filename: string;
  mime_type: string;
  role: AttachmentRole;
  content_b64?: string | null;
  text_content?: string | null;
  size_bytes?: number | null;
}

export interface LineItemInput {
  sku: string;
  description: string;
  hs_code: string;
  quantity: number;
  unit_price_usd: number;
  declared_total_usd: number;
}

export interface ShipmentAuditInput {
  case_ref?: string;
  supplier_name: string;
  supplier_domain?: string;
  origin_country: string;
  origin_port: string;
  destination_port: string;
  shipment_date: string;
  declared_value_usd: number;
  currency?: string;
  invoice_text?: string;
  line_items: LineItemInput[];
  attachments: AttachmentInput[];
  encrypt_vault: boolean;
}

export interface ClaimAuditInput {
  case_ref?: string;
  claimant_name: string;
  vendor_name?: string;
  policy_number: string;
  incident_date: string;
  incident_location: string;
  claimed_cause: string;
  claimed_amount_usd: number;
  claim_narrative?: string;
  repair_invoice_text?: string;
  line_items: LineItemInput[];
  attachments: AttachmentInput[];
  encrypt_vault: boolean;
}

export interface DemoScenario {
  id: string;
  workflow: WorkflowType;
  label: string;
  expected_verdict: VerdictType;
  payload: ShipmentAuditInput | ClaimAuditInput;
}

export interface SubnetResult {
  subnet_id: string;
  subnet_name: string;
  role: string;
  mode: ExecutionMode;
  status: SubnetStatus;
  latency_ms: number;
  confidence: number;
  risk_signal: number;
  summary: string;
  flags: string[];
  findings: Record<string, unknown>;
  raw_digest: string;
  estimated_usd_cost: number;
  web2_baseline_usd_cost: number;
}

export interface CostTelemetry {
  themis_subnet_usd: number;
  web2_baseline_usd: number;
  savings_usd: number;
  savings_pct: number;
  total_latency_ms: number;
  live_subnets_count: number;
  fallback_subnets_count: number;
  simulated_subnets_count?: number;
}

export interface BittensorAnchor {
  subnet: string;
  block_number: number | null;
  state_root: string | null;
  parent_hash: string | null;
}

export interface DossierSignature {
  algorithm: string;
  nist_standard: string;
  key_id?: string;
  payload_sha256: string;
  ed25519_sig_b64: string;
  ed25519_pub_b64: string;
  ml_dsa_65_sig_b64: string;
  ml_dsa_65_pub_b64: string;
  signed_at: string;
}

export interface ThemisDossier {
  schema_version: string;
  case_id: string;
  case_ref: string;
  is_demo?: boolean;
  workflow: WorkflowType;
  title: string;
  created_at: string;
  exposure_usd: number;
  risk_score: number;
  verdict: VerdictType;
  fraud_prevented_usd: number;
  flags: string[];
  telemetry: CostTelemetry;
  bittensor_anchor?: BittensorAnchor;
  subnet_trace: SubnetResult[];
  local_checks?: { risk_signal: number; flags: string[]; line_items_checked: number };
  artifact_forensics?: {
    files_inspected: number;
    duplicate_matches: Array<{
      filename: string;
      matched_case_id: string;
      matched_filename: string;
      match_type: string;
      hamming_distance: number;
    }>;
    file_reports: Array<Record<string, unknown>>;
  };
  privacy_controls: {
    tee_attestation_verified?: boolean;
    osint_pii_minimized: boolean;
    vault_encrypted: boolean;
    vault_kem: string | null;
  };
  signature: DossierSignature;
}

export interface VaultEnvelope {
  kem_algorithm: string;
  nist_standard: string;
  aead_algorithm: string;
  kem_ciphertext_b64: string;
  nonce_b64: string;
  ciphertext_b64: string;
  aad_b64: string;
}

export interface AuditResponse {
  dossier: ThemisDossier;
  vault_envelope: VaultEnvelope | null;
}

export interface CaseSummary {
  case_id: string;
  workflow: WorkflowType;
  title: string;
  verdict: VerdictType;
  risk_score: number;
  created_at: string;
  payload_sha256: string;
  has_vault_envelope: boolean;
}

export interface VerifyResponse {
  valid: boolean;
  sha256_match: boolean;
  ed25519_valid: boolean;
  ml_dsa_65_valid: boolean;
  key_trusted: boolean;
  key_id?: string | null;
  computed_sha256?: string | null;
  errors: string[];
}

export interface HealthResponse {
  status: string;
  service: string;
  env: string;
  subnets_live_configured: Record<string, boolean>;
}
