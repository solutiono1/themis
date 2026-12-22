"""Pydantic domain schemas for Themis Pre-Shipment, Cargo Claim, Subnet Traces, and PQ Dossiers."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field

WorkflowType = Literal["shipment_audit", "claim_audit"]
VerdictType = Literal["APPROVE", "HOLD_FOR_REVIEW", "ESCALATE_SIU", "REJECT"]
ExecutionMode = Literal["live", "fallback"]
SubnetStatus = Literal["ok", "degraded", "skipped"]
AttachmentRole = Literal[
    "invoice",
    "bill_of_lading",
    "damage_photo",
    "inspection_photo",
    "policy",
    "other",
]


class AttachmentInput(BaseModel):
    """Uploaded document or media attachment associated with a case."""

    filename: str = Field(..., min_length=1, max_length=255)
    mime_type: str = Field(..., min_length=3, max_length=120)
    role: AttachmentRole = "other"
    content_b64: str | None = None
    text_content: str | None = None
    size_bytes: int | None = None


class LineItemInput(BaseModel):
    """Structured commercial invoice, packing list, or repair quote line item."""

    sku: str = ""
    description: str = Field(..., min_length=1)
    hs_code: str = ""
    quantity: float = Field(..., gt=0)
    unit_price_usd: float = Field(..., ge=0)
    declared_total_usd: float = Field(..., ge=0)


class ShipmentAuditInput(BaseModel):
    """Workflow 1: Pre-Shipment & Customs Gate input payload."""

    case_ref: str = ""
    supplier_name: str = Field(..., min_length=2)
    supplier_domain: str = ""
    origin_country: str = Field(..., min_length=2)
    origin_port: str = Field(..., min_length=2)
    destination_port: str = Field(..., min_length=2)
    shipment_date: str = Field(..., min_length=4)
    declared_value_usd: float = Field(..., ge=0)
    currency: str = "USD"
    invoice_text: str = ""
    line_items: list[LineItemInput] = Field(default_factory=list)
    attachments: list[AttachmentInput] = Field(default_factory=list)
    enforce_tee: bool = True
    encrypt_vault: bool = True
    demo_scenario: str | None = None


class ClaimAuditInput(BaseModel):
    """Workflow 2: Post-Delivery Cargo & Damage Claim Gate input payload."""

    case_ref: str = ""
    claimant_name: str = Field(..., min_length=2)
    vendor_name: str = ""
    policy_number: str = Field(..., min_length=2)
    incident_date: str = Field(..., min_length=4)
    incident_location: str = Field(..., min_length=2)
    claimed_cause: str = Field(..., min_length=2)
    claimed_amount_usd: float = Field(..., ge=0)
    claim_narrative: str = ""
    repair_invoice_text: str = ""
    line_items: list[LineItemInput] = Field(default_factory=list)
    attachments: list[AttachmentInput] = Field(default_factory=list)
    enforce_tee: bool = True
    encrypt_vault: bool = True
    demo_scenario: str | None = None


class SubnetResult(BaseModel):
    """Uniform output envelope returned by every Bittensor subnet adapter."""

    subnet_id: str
    subnet_name: str
    role: str
    mode: ExecutionMode
    status: SubnetStatus = "ok"
    latency_ms: int = Field(..., ge=0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    risk_signal: float = Field(..., ge=0.0, le=1.0)
    summary: str
    flags: list[str] = Field(default_factory=list)
    findings: dict[str, Any] = Field(default_factory=dict)
    raw_digest: str
    estimated_usd_cost: float = Field(..., ge=0.0)
    web2_baseline_usd_cost: float = Field(..., ge=0.0)


class CostTelemetry(BaseModel):
    """Aggregated compute cost and savings telemetry vs. centralized Web2 SaaS."""

    themis_subnet_usd: float
    web2_baseline_usd: float
    savings_usd: float
    savings_pct: float
    total_latency_ms: int
    live_subnets_count: int
    fallback_subnets_count: int


class VerifyRequest(BaseModel):
    """Request payload for verifying a PQ-signed Themis dossier."""

    dossier: dict[str, Any]


class VerifyResponse(BaseModel):
    """Verification status returned by /api/v1/verify."""

    valid: bool
    sha256_match: bool
    ed25519_valid: bool
    ml_dsa_65_valid: bool
    key_trusted: bool
    key_id: str | None = None
    computed_sha256: str | None = None
    errors: list[str] = Field(default_factory=list)


class CaseSummary(BaseModel):
    """Lightweight summary row for case history listings."""

    case_id: str
    workflow: WorkflowType
    title: str
    verdict: VerdictType
    risk_score: int
    created_at: str
    payload_sha256: str
    has_vault_envelope: bool
