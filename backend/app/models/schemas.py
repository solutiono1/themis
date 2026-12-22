"""Pydantic domain schemas for Themis Pre-Shipment, Cargo Claim, Subnet Traces, and PQ Dossiers."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field

MAX_TEXT = 100_000
MAX_ATTACHMENTS = 8
MAX_LINE_ITEMS = 500
MAX_AMOUNT = 1e12

WorkflowType = Literal["shipment_audit", "claim_audit"]
VerdictType = Literal["APPROVE", "HOLD_FOR_REVIEW", "ESCALATE_SIU", "REJECT"]
ExecutionMode = Literal["live", "fallback", "simulated"]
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
    text_content: str | None = Field(None, max_length=MAX_TEXT)
    size_bytes: int | None = None


class LineItemInput(BaseModel):
    """Structured commercial invoice, packing list, or repair quote line item."""

    sku: str = Field("", max_length=300)
    description: str = Field(..., min_length=1, max_length=300)
    hs_code: str = Field("", max_length=300)
    quantity: float = Field(..., gt=0, le=MAX_AMOUNT, allow_inf_nan=False)
    unit_price_usd: float = Field(..., ge=0, le=MAX_AMOUNT, allow_inf_nan=False)
    declared_total_usd: float = Field(..., ge=0, le=MAX_AMOUNT, allow_inf_nan=False)


class ShipmentAuditInput(BaseModel):
    """Workflow 1: Pre-Shipment & Customs Gate input payload."""

    case_ref: str = Field("", max_length=300)
    supplier_name: str = Field(..., min_length=2, max_length=300)
    supplier_domain: str = Field("", max_length=300)
    origin_country: str = Field(..., min_length=2, max_length=300)
    origin_port: str = Field(..., min_length=2, max_length=300)
    destination_port: str = Field(..., min_length=2, max_length=300)
    shipment_date: str = Field(..., min_length=4, max_length=300)
    declared_value_usd: float = Field(..., ge=0, le=MAX_AMOUNT, allow_inf_nan=False)
    currency: str = Field("USD", max_length=10)
    invoice_text: str = Field("", max_length=MAX_TEXT)
    line_items: list[LineItemInput] = Field(default_factory=list, max_length=MAX_LINE_ITEMS)
    attachments: list[AttachmentInput] = Field(default_factory=list, max_length=MAX_ATTACHMENTS)
    encrypt_vault: bool = True


class ClaimAuditInput(BaseModel):
    """Workflow 2: Post-Delivery Cargo & Damage Claim Gate input payload."""

    case_ref: str = Field("", max_length=300)
    claimant_name: str = Field(..., min_length=2, max_length=300)
    vendor_name: str = Field("", max_length=300)
    policy_number: str = Field(..., min_length=2, max_length=300)
    incident_date: str = Field(..., min_length=4, max_length=300)
    incident_location: str = Field(..., min_length=2, max_length=300)
    claimed_cause: str = Field(..., min_length=2, max_length=2000)
    claimed_amount_usd: float = Field(..., ge=0, le=MAX_AMOUNT, allow_inf_nan=False)
    claim_narrative: str = Field("", max_length=MAX_TEXT)
    repair_invoice_text: str = Field("", max_length=MAX_TEXT)
    line_items: list[LineItemInput] = Field(default_factory=list, max_length=MAX_LINE_ITEMS)
    attachments: list[AttachmentInput] = Field(default_factory=list, max_length=MAX_ATTACHMENTS)
    encrypt_vault: bool = True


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
    simulated_subnets_count: int = 0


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
