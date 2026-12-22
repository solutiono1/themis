"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  ShieldAlert,
  FileUp,
  FileText,
  Play,
  Download,
  ExternalLink,
  ShieldCheck,
  Lock,
  Trash2,
  Loader2,
  Blocks,
  Fingerprint,
} from "lucide-react";
import { auditClaim, auditShipment, listDemos, runDemo, type BatchManifestRow } from "@/lib/api";
import { downloadExecutivePdfCertificate } from "@/lib/pdfCertificate";
import type {
  AttachmentInput,
  AuditResponse,
  ClaimAuditInput,
  DemoScenario,
  LineItemInput,
  ShipmentAuditInput,
  WorkflowType,
} from "@/lib/types";
import { BatchManifestPanel } from "./BatchManifestPanel";
import { SubnetTraceGrid } from "./SubnetTraceGrid";
import { VerdictBadge } from "./VerdictBadge";

const DEFAULT_SHIPMENT: ShipmentAuditInput = {
  case_ref: "SHP-2026-1042",
  supplier_name: "Shenzhen Nova Optics Co., Ltd.",
  supplier_domain: "novaoptics-example.com",
  origin_country: "CN",
  origin_port: "Yantian / Shenzhen",
  destination_port: "Rotterdam",
  shipment_date: "2026-12-18",
  declared_value_usd: 42500,
  currency: "USD",
  invoice_text:
    "COMMERCIAL INVOICE INV-1042 | Incoterms: CIF Rotterdam | Industrial optical sensors & power modules.",
  line_items: [
    {
      sku: "OPT-400",
      description: "Industrial Optical Inspection Sensor Array",
      hs_code: "9031.49",
      quantity: 50,
      unit_price_usd: 650,
      declared_total_usd: 32500,
    },
    {
      sku: "PSU-24V",
      description: "DIN-Rail Regulated Power Modules (24V)",
      hs_code: "8504.40",
      quantity: 200,
      unit_price_usd: 50,
      declared_total_usd: 10000,
    },
  ],
  attachments: [],
  enforce_tee: true,
  encrypt_vault: true,
  demo_scenario: null,
};

const DEFAULT_CLAIM: ClaimAuditInput = {
  case_ref: "CLM-2026-5520",
  claimant_name: "Meridian Cold-Chain Imports LLC",
  vendor_name: "QuickFix Marine & Container Repair",
  policy_number: "MAR-POL-77312",
  incident_date: "2026-12-08",
  incident_location: "Port of Long Beach, CA",
  claimed_cause: "Severe hailstorm and flash flood roof breach during yard staging",
  claimed_amount_usd: 64800,
  claim_narrative:
    "Container suffered hail impact and water intrusion during terminal staging. Full cold-chain sensor pallet loss claimed.",
  repair_invoice_text:
    "REPAIR INVOICE #QF-209 | Emergency Roof Reseal + Salvage | Total Due: $64,800.",
  line_items: [
    {
      sku: "REP-ROOF-01",
      description: "Emergency Container Roof Panel & Weld",
      hs_code: "",
      quantity: 1,
      unit_price_usd: 12000,
      declared_total_usd: 19800,
    },
    {
      sku: "LOSS-INV-02",
      description: "Water-Damaged Cold-Chain Sensors (Total Loss)",
      hs_code: "",
      quantity: 30,
      unit_price_usd: 1300,
      declared_total_usd: 45000,
    },
  ],
  attachments: [],
  enforce_tee: true,
  encrypt_vault: true,
  demo_scenario: null,
};

const PIPELINE_SUBNETS = [
  { id: "SN114", name: "SOMA / Bitts", role: "Context Compression" },
  { id: "SN28", name: "SayGM TEE", role: "Multimodal Forensics" },
  { id: "SN4", name: "Targon", role: "Confidential Enclave" },
  { id: "SN64", name: "Chutes", role: "Line-Item & HS Audit" },
  { id: "SN22", name: "Desearch", role: "Web Corroboration" },
  { id: "SN13", name: "Data Universe", role: "Social Adverse Media" },
  { id: "SN19", name: "Blockmachine", role: "Finney Block Anchor" },
  { id: "SN45", name: "AlphaRidge", role: "Corridor Signals" },
];

function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = String(reader.result || "");
      const idx = result.indexOf(",");
      resolve(idx >= 0 ? result.slice(idx + 1) : result);
    };
    reader.onerror = () => reject(new Error(`Failed to read ${file.name}`));
    reader.readAsDataURL(file);
  });
}

const INPUT_CLS =
  "w-full rounded-md bg-white border border-[#D8D5CD] px-3 py-2 text-sm text-[#141413] placeholder:text-[#8C8980] focus:border-[#141413] focus:outline-none focus:ring-2 focus:ring-[#141413]/10 transition-colors";

export function WorkbenchClient() {
  const [workflow, setWorkflow] = useState<WorkflowType>("shipment_audit");
  const [activeMode, setActiveMode] = useState<"shipment_audit" | "claim_audit" | "batch_csv">(
    "shipment_audit",
  );
  const [shipment, setShipment] = useState<ShipmentAuditInput>(DEFAULT_SHIPMENT);
  const [claim, setClaim] = useState<ClaimAuditInput>(DEFAULT_CLAIM);
  const [consent, setConsent] = useState(true);
  const [demos, setDemos] = useState<DemoScenario[]>([]);
  const [running, setRunning] = useState(false);
  const [runningLabel, setRunningLabel] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AuditResponse | null>(null);

  useEffect(() => {
    listDemos()
      .then((res) => setDemos(res.demos))
      .catch(() => {
        // Backend may be offline
      });
  }, []);

  const currentAttachments =
    workflow === "shipment_audit" ? shipment.attachments : claim.attachments;
  const currentLineItems =
    workflow === "shipment_audit" ? shipment.line_items : claim.line_items;

  function setCurrentAttachments(next: AttachmentInput[]) {
    if (workflow === "shipment_audit") {
      setShipment((prev) => ({ ...prev, attachments: next }));
    } else {
      setClaim((prev) => ({ ...prev, attachments: next }));
    }
  }

  function updateLineItem(idx: number, patch: Partial<LineItemInput>) {
    const updated = currentLineItems.map((item, i) =>
      i === idx ? { ...item, ...patch } : item,
    );
    if (workflow === "shipment_audit") {
      setShipment((prev) => ({ ...prev, line_items: updated }));
    } else {
      setClaim((prev) => ({ ...prev, line_items: updated }));
    }
  }

  async function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const files = e.target.files;
    if (!files || files.length === 0) return;
    setError(null);
    const added: AttachmentInput[] = [];
    for (const file of Array.from(files).slice(0, 4)) {
      if (file.size > 10 * 1024 * 1024) {
        setError(`File "${file.name}" exceeds 10 MB limit.`);
        continue;
      }
      const b64 = await fileToBase64(file);
      const role = file.type.startsWith("image/")
        ? workflow === "claim_audit"
          ? "damage_photo"
          : "inspection_photo"
        : "invoice";
      added.push({
        filename: file.name,
        mime_type: file.type || "application/octet-stream",
        role,
        content_b64: b64,
        size_bytes: file.size,
      });
    }
    setCurrentAttachments([...currentAttachments, ...added]);
    e.target.value = "";
  }

  async function handleRunDemo(scenario: DemoScenario) {
    setError(null);
    setWorkflow(scenario.workflow);
    setActiveMode(scenario.workflow);
    if (scenario.workflow === "shipment_audit") {
      setShipment(scenario.payload as ShipmentAuditInput);
    } else {
      setClaim(scenario.payload as ClaimAuditInput);
    }
    setRunning(true);
    setRunningLabel(`Auditing "${scenario.label}" across 8 Bittensor subnets...`);
    try {
      const res = await runDemo(scenario.id);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run scenario.");
    } finally {
      setRunning(false);
      setRunningLabel(null);
    }
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!consent) {
      setError("Please confirm submission authority and Terms/Privacy consent before auditing.");
      return;
    }
    setError(null);
    setRunning(true);
    setRunningLabel(
      workflow === "shipment_audit"
        ? "Auditing Pre-Shipment Gate across 8 Bittensor subnets..."
        : "Adjudicating Cargo Claim across 8 Bittensor subnets...",
    );
    try {
      const res =
        workflow === "shipment_audit"
          ? await auditShipment({ ...shipment, demo_scenario: null })
          : await auditClaim({ ...claim, demo_scenario: null });
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Audit failed.");
    } finally {
      setRunning(false);
      setRunningLabel(null);
    }
  }

  function handleDownloadDossier() {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result.dossier, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${result.dossier.case_id}-pq-dossier.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  const dossier = result?.dossier;
  const duplicates = dossier?.artifact_forensics?.duplicate_matches ?? [];

  return (
    <div className="space-y-6">
      {/* Header Strip */}
      <section className="rounded-xl bg-white border border-[#E5E3DD] p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
              Command Workbench · Bittensor + NIST PQC
            </p>
            <h1 className="font-editorial text-3xl sm:text-4xl text-[#141413] mt-1">
              Run a live multi-subnet audit.
            </h1>
          </div>

          <div className="inline-flex flex-wrap p-1 rounded-lg bg-[#F5F4F1] border border-[#E5E3DD] self-start gap-1">
            <button
              type="button"
              onClick={() => {
                setWorkflow("shipment_audit");
                setActiveMode("shipment_audit");
              }}
              className={`px-3.5 py-2 rounded-md text-xs font-medium transition-colors ${
                activeMode === "shipment_audit"
                  ? "bg-[#141413] text-white"
                  : "text-[#66645E] hover:text-[#141413]"
              }`}
            >
              Pre-Shipment Gate
            </button>
            <button
              type="button"
              onClick={() => {
                setWorkflow("claim_audit");
                setActiveMode("claim_audit");
              }}
              className={`px-3.5 py-2 rounded-md text-xs font-medium transition-colors ${
                activeMode === "claim_audit"
                  ? "bg-[#141413] text-white"
                  : "text-[#66645E] hover:text-[#141413]"
              }`}
            >
              Cargo Claim Gate
            </button>
            <button
              type="button"
              onClick={() => setActiveMode("batch_csv")}
              className={`px-3.5 py-2 rounded-md text-xs font-medium transition-colors ${
                activeMode === "batch_csv"
                  ? "bg-[#141413] text-white"
                  : "text-[#66645E] hover:text-[#141413]"
              }`}
            >
              Batch CSV Manifest
            </button>
          </div>
        </div>

        {demos.length > 0 && (
          <div className="mt-5 pt-4 border-t border-[#E5E3DD] flex flex-wrap items-center gap-2">
            <span className="font-mono text-[10px] uppercase tracking-wider text-[#8C8980] mr-1">
              Scenarios:
            </span>
            {demos.map((d) => (
              <button
                key={d.id}
                type="button"
                disabled={running}
                onClick={() => handleRunDemo(d)}
                className="btn-secondary !py-1.5 !px-3 !text-xs disabled:opacity-50"
              >
                <span
                  className={`h-2 w-2 rounded-full ${
                    d.expected_verdict === "APPROVE" ? "bg-[#16A34A]" : "bg-[#DC2626]"
                  }`}
                />
                <span>{d.label}</span>
              </button>
            ))}
          </div>
        )}
      </section>

      {error && (
        <div className="rounded-xl bg-[#FEF2F2] border border-[#FECACA] px-4 py-3 text-sm text-[#991B1B] flex items-center gap-2.5">
          <ShieldAlert className="h-4 w-4 shrink-0 text-[#DC2626]" />
          <span>{error}</span>
        </div>
      )}

      {/* Batch CSV Manifest Screening Mode */}
      {activeMode === "batch_csv" ? (
        <BatchManifestPanel
          onSelectForDeepAudit={(row: BatchManifestRow) => {
            setShipment((prev) => ({
              ...prev,
              case_ref: row.case_ref,
              supplier_name: row.supplier_name,
              supplier_domain: row.supplier_domain,
              origin_country: row.origin_country,
              origin_port: row.origin_port,
              destination_port: row.destination_port,
              declared_value_usd: row.declared_value_usd,
              invoice_text: `MANIFEST ROW ${row.case_ref} | HS ${row.hs_code} | ${row.description} | Declared Value: $${row.declared_value_usd}`,
              line_items: [
                {
                  sku: row.case_ref,
                  description: row.description,
                  hs_code: row.hs_code,
                  quantity: 1,
                  unit_price_usd: row.declared_value_usd,
                  declared_total_usd: row.declared_value_usd,
                },
              ],
            }));
            setWorkflow("shipment_audit");
            setActiveMode("shipment_audit");
          }}
        />
      ) : (
      /* Split Workspace */
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
        {/* Left: Intake Form */}
        <form
          onSubmit={handleSubmit}
          className="xl:col-span-5 rounded-xl bg-white border border-[#E5E3DD] p-5 space-y-4"
        >
          <div className="flex items-center justify-between border-b border-[#E5E3DD] pb-3">
            <h2 className="font-mono text-[11px] font-semibold uppercase tracking-wider text-[#141413]">
              {workflow === "shipment_audit" ? "Pre-Shipment Intake" : "Cargo Claim Intake"}
            </h2>
            <span className="font-mono text-[10px] text-[#8C8980]">TEE PII-Protected</span>
          </div>

          {workflow === "shipment_audit" ? (
            <div className="space-y-3">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Supplier Name</span>
                  <input
                    required
                    value={shipment.supplier_name}
                    onChange={(e) => setShipment({ ...shipment, supplier_name: e.target.value })}
                    className={INPUT_CLS}
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Supplier Domain</span>
                  <input
                    value={shipment.supplier_domain || ""}
                    onChange={(e) => setShipment({ ...shipment, supplier_domain: e.target.value })}
                    className={`${INPUT_CLS} font-mono`}
                  />
                </label>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Country</span>
                  <input
                    required
                    value={shipment.origin_country}
                    onChange={(e) => setShipment({ ...shipment, origin_country: e.target.value })}
                    className={`${INPUT_CLS} font-mono`}
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Origin Port</span>
                  <input
                    required
                    value={shipment.origin_port}
                    onChange={(e) => setShipment({ ...shipment, origin_port: e.target.value })}
                    className={INPUT_CLS}
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Dest. Port</span>
                  <input
                    required
                    value={shipment.destination_port}
                    onChange={(e) => setShipment({ ...shipment, destination_port: e.target.value })}
                    className={INPUT_CLS}
                  />
                </label>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Shipment Date</span>
                  <input
                    type="date"
                    required
                    value={shipment.shipment_date}
                    onChange={(e) => setShipment({ ...shipment, shipment_date: e.target.value })}
                    className={`${INPUT_CLS} font-mono`}
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Declared Value (USD)</span>
                  <input
                    type="number"
                    min={0}
                    step="0.01"
                    required
                    value={shipment.declared_value_usd}
                    onChange={(e) =>
                      setShipment({ ...shipment, declared_value_usd: Number(e.target.value) })
                    }
                    className={`${INPUT_CLS} font-mono tabular-nums`}
                  />
                </label>
              </div>

              <label className="block space-y-1">
                <span className="text-xs font-medium text-[#3D3B37]">Invoice / BoL Text (TEE)</span>
                <textarea
                  rows={3}
                  value={shipment.invoice_text || ""}
                  onChange={(e) => setShipment({ ...shipment, invoice_text: e.target.value })}
                  className={`${INPUT_CLS} font-mono text-xs`}
                />
              </label>
            </div>
          ) : (
            <div className="space-y-3">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Claimant Name</span>
                  <input
                    required
                    value={claim.claimant_name}
                    onChange={(e) => setClaim({ ...claim, claimant_name: e.target.value })}
                    className={INPUT_CLS}
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Policy Number</span>
                  <input
                    required
                    value={claim.policy_number}
                    onChange={(e) => setClaim({ ...claim, policy_number: e.target.value })}
                    className={`${INPUT_CLS} font-mono`}
                  />
                </label>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Repair Vendor</span>
                  <input
                    value={claim.vendor_name || ""}
                    onChange={(e) => setClaim({ ...claim, vendor_name: e.target.value })}
                    className={INPUT_CLS}
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Incident Location</span>
                  <input
                    required
                    value={claim.incident_location}
                    onChange={(e) => setClaim({ ...claim, incident_location: e.target.value })}
                    className={INPUT_CLS}
                  />
                </label>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Incident Date</span>
                  <input
                    type="date"
                    required
                    value={claim.incident_date}
                    onChange={(e) => setClaim({ ...claim, incident_date: e.target.value })}
                    className={`${INPUT_CLS} font-mono`}
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs font-medium text-[#3D3B37]">Claimed Amount (USD)</span>
                  <input
                    type="number"
                    min={0}
                    step="0.01"
                    required
                    value={claim.claimed_amount_usd}
                    onChange={(e) =>
                      setClaim({ ...claim, claimed_amount_usd: Number(e.target.value) })
                    }
                    className={`${INPUT_CLS} font-mono tabular-nums`}
                  />
                </label>
              </div>

              <label className="block space-y-1">
                <span className="text-xs font-medium text-[#3D3B37]">Claimed Cause</span>
                <input
                  required
                  value={claim.claimed_cause}
                  onChange={(e) => setClaim({ ...claim, claimed_cause: e.target.value })}
                  className={INPUT_CLS}
                />
              </label>

              <label className="block space-y-1">
                <span className="text-xs font-medium text-[#3D3B37]">Claim Narrative (TEE)</span>
                <textarea
                  rows={3}
                  value={claim.claim_narrative || ""}
                  onChange={(e) => setClaim({ ...claim, claim_narrative: e.target.value })}
                  className={`${INPUT_CLS} font-mono text-xs`}
                />
              </label>
            </div>
          )}

          {/* Line Items */}
          <div className="space-y-2 pt-2 border-t border-[#E5E3DD]">
            <span className="font-mono text-[10px] uppercase tracking-wider text-[#8C8980]">
              Line Items ({currentLineItems.length})
            </span>
            <div className="space-y-2">
              {currentLineItems.map((li, i) => (
                <div
                  key={i}
                  className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-2.5 grid grid-cols-12 gap-2 text-xs"
                >
                  <input
                    value={li.description}
                    onChange={(e) => updateLineItem(i, { description: e.target.value })}
                    className="col-span-7 bg-transparent border-b border-[#E5E3DD] pb-1 text-[#141413] focus:border-[#141413] focus:outline-none"
                  />
                  <input
                    value={li.hs_code}
                    onChange={(e) => updateLineItem(i, { hs_code: e.target.value })}
                    placeholder="HS Code"
                    className="col-span-5 bg-transparent border-b border-[#E5E3DD] pb-1 font-mono text-[#66645E] focus:border-[#141413] focus:outline-none"
                  />
                  <input
                    type="number"
                    min={1}
                    value={li.quantity}
                    onChange={(e) => updateLineItem(i, { quantity: Number(e.target.value) })}
                    className="col-span-3 bg-white border border-[#E5E3DD] rounded px-2 py-1 font-mono text-[#141413]"
                  />
                  <input
                    type="number"
                    min={0}
                    value={li.unit_price_usd}
                    onChange={(e) => updateLineItem(i, { unit_price_usd: Number(e.target.value) })}
                    className="col-span-4 bg-white border border-[#E5E3DD] rounded px-2 py-1 font-mono text-[#141413]"
                  />
                  <input
                    type="number"
                    min={0}
                    value={li.declared_total_usd}
                    onChange={(e) =>
                      updateLineItem(i, { declared_total_usd: Number(e.target.value) })
                    }
                    className="col-span-5 bg-white border border-[#E5E3DD] rounded px-2 py-1 font-mono font-semibold text-[#9A5B1A]"
                  />
                </div>
              ))}
            </div>
          </div>

          {/* Evidence Upload */}
          <div className="space-y-2 pt-2 border-t border-[#E5E3DD]">
            <label className="flex items-center justify-between cursor-pointer rounded-lg border border-dashed border-[#C8C4BA] hover:border-[#141413] bg-[#F8F7F4] px-3.5 py-3 transition-colors">
              <div className="flex items-center gap-2.5 text-xs text-[#3D3B37]">
                <FileUp className="h-4 w-4 text-[#9A5B1A]" />
                <span>Attach PDF invoice or damage photo (EXIF / C2PA / dHash checked)</span>
              </div>
              <input
                type="file"
                multiple
                accept="image/png,image/jpeg,image/webp,application/pdf,text/plain"
                onChange={handleFileUpload}
                className="hidden"
              />
            </label>

            {currentAttachments.length > 0 && (
              <div className="space-y-1.5">
                {currentAttachments.map((att, idx) => (
                  <div
                    key={`${att.filename}-${idx}`}
                    className="flex items-center justify-between text-xs bg-[#F8F7F4] border border-[#E5E3DD] rounded-md px-3 py-1.5"
                  >
                    <span className="truncate font-mono text-[#141413]">
                      {att.filename} <span className="text-[#8C8980]">({att.role})</span>
                    </span>
                    <button
                      type="button"
                      onClick={() =>
                        setCurrentAttachments(currentAttachments.filter((_, i) => i !== idx))
                      }
                      className="text-[#8C8980] hover:text-[#DC2626]"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Security Controls & Form Consent */}
          <div className="grid grid-cols-2 gap-2.5 pt-2 border-t border-[#E5E3DD]">
            <label className="flex items-center gap-2 text-xs text-[#3D3B37] bg-[#F8F7F4] border border-[#E5E3DD] rounded-md px-3 py-2 cursor-pointer">
              <input
                type="checkbox"
                checked={workflow === "shipment_audit" ? shipment.enforce_tee : claim.enforce_tee}
                onChange={(e) =>
                  workflow === "shipment_audit"
                    ? setShipment({ ...shipment, enforce_tee: e.target.checked })
                    : setClaim({ ...claim, enforce_tee: e.target.checked })
                }
                className="accent-[#141413]"
              />
              <Lock className="h-3.5 w-3.5 text-[#9A5B1A]" />
              <span>Enforce TEE</span>
            </label>
            <label className="flex items-center gap-2 text-xs text-[#3D3B37] bg-[#F8F7F4] border border-[#E5E3DD] rounded-md px-3 py-2 cursor-pointer">
              <input
                type="checkbox"
                checked={
                  workflow === "shipment_audit" ? shipment.encrypt_vault : claim.encrypt_vault
                }
                onChange={(e) =>
                  workflow === "shipment_audit"
                    ? setShipment({ ...shipment, encrypt_vault: e.target.checked })
                    : setClaim({ ...claim, encrypt_vault: e.target.checked })
                }
                className="accent-[#141413]"
              />
              <ShieldCheck className="h-3.5 w-3.5 text-[#16A34A]" />
              <span>ML-KEM Vault</span>
            </label>
          </div>

          <label className="flex items-start gap-2 text-[11px] text-[#66645E] cursor-pointer pt-1">
            <input
              type="checkbox"
              checked={consent}
              onChange={(e) => setConsent(e.target.checked)}
              className="mt-0.5 accent-[#141413]"
            />
            <span>
              I confirm commercial authority (18+) to audit these records and agree to the{" "}
              <Link href="/terms" className="underline text-[#141413]">
                Terms
              </Link>{" "}
              and{" "}
              <Link href="/privacy" className="underline text-[#141413]">
                Privacy Policy
              </Link>
              .
            </span>
          </label>

          <button type="submit" disabled={running} className="btn-primary w-full disabled:opacity-50">
            {running ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Executing Bittensor Pipeline...</span>
              </>
            ) : (
              <>
                <Play className="h-4 w-4" />
                <span>Run 8-Subnet Audit &amp; PQ Seal</span>
              </>
            )}
          </button>
        </form>

        {/* Right: Results & Live Trace */}
        <div className="xl:col-span-7 space-y-4">
          {running ? (
            <div className="rounded-xl bg-white border border-[#E5E3DD] p-6 space-y-4">
              <div className="flex items-center gap-3">
                <Loader2 className="h-5 w-5 text-[#9A5B1A] animate-spin" />
                <div>
                  <h3 className="text-sm font-semibold text-[#141413]">
                    {runningLabel || "Orchestrating Bittensor Subnets..."}
                  </h3>
                  <p className="text-xs text-[#66645E]">
                    Running PDF/EXIF/dHash forensics, TEE enclaves, live OSINT, and Finney RPC.
                  </p>
                </div>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                {PIPELINE_SUBNETS.map((s) => (
                  <div
                    key={s.id}
                    className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3 animate-pulse"
                  >
                    <span className="font-mono text-[11px] font-semibold text-[#9A5B1A]">
                      {s.id}
                    </span>
                    <p className="text-xs font-medium text-[#141413] mt-1">{s.name}</p>
                    <p className="text-[10px] text-[#8C8980]">{s.role}</p>
                  </div>
                ))}
              </div>
            </div>
          ) : dossier ? (
            <>
              {duplicates.length > 0 && (
                <div className="rounded-xl bg-[#FEF2F2] border border-[#FECACA] p-4 flex items-start gap-3">
                  <Fingerprint className="h-5 w-5 text-[#DC2626] shrink-0 mt-0.5" />
                  <div className="text-xs text-[#991B1B] space-y-1">
                    <div className="font-mono font-semibold uppercase">
                      Cross-Case Duplicate Media Fraud Detected
                    </div>
                    {duplicates.map((m, idx) => (
                      <p key={idx}>
                        <code>{m.filename}</code> matched prior case{" "}
                        <Link
                          href={`/cases/${m.matched_case_id}`}
                          className="underline font-mono font-semibold"
                        >
                          {m.matched_case_id}
                        </Link>{" "}
                        ({m.match_type}, hamming={m.hamming_distance}).
                      </p>
                    ))}
                  </div>
                </div>
              )}

              <div className="rounded-xl bg-white border border-[#E5E3DD] p-5 space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="font-mono text-xs text-[#66645E]">{dossier.case_id}</span>
                      <VerdictBadge verdict={dossier.verdict} />
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-mono bg-[#ECFDF3] text-[#15803D] border border-[#BBF7D0]">
                        <ShieldCheck className="h-3 w-3" />
                        PQ-SEALED
                      </span>
                    </div>
                    <h2 className="font-editorial text-2xl sm:text-3xl text-[#141413]">
                      {dossier.title}
                    </h2>
                  </div>

                  <div className="text-left sm:text-right">
                    <div className="font-mono text-[10px] text-[#8C8980] uppercase">Risk Score</div>
                    <div
                      className={`font-editorial text-4xl tabular-nums ${
                        dossier.risk_score >= 60
                          ? "text-[#DC2626]"
                          : dossier.risk_score >= 35
                            ? "text-[#D97706]"
                            : "text-[#16A34A]"
                      }`}
                    >
                      {dossier.risk_score}
                      <span className="text-base text-[#8C8980]">/100</span>
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-3 border-t border-[#E5E3DD]">
                  <div className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3">
                    <div className="font-mono text-[10px] text-[#8C8980]">LIVE SUBNETS</div>
                    <div className="text-base font-mono font-semibold text-[#15803D] tabular-nums mt-0.5">
                      {dossier.telemetry.live_subnets_count} / {dossier.subnet_trace.length}
                    </div>
                  </div>
                  <div className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3">
                    <div className="font-mono text-[10px] text-[#8C8980]">COMPUTE SAVINGS</div>
                    <div className="text-base font-mono font-semibold text-[#141413] tabular-nums mt-0.5">
                      {dossier.telemetry.savings_pct}%
                    </div>
                    <div className="text-[10px] font-mono text-[#8C8980]">
                      ${dossier.telemetry.themis_subnet_usd.toFixed(3)} vs $
                      {dossier.telemetry.web2_baseline_usd.toFixed(2)}
                    </div>
                  </div>
                  <div className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3">
                    <div className="font-mono text-[10px] text-[#8C8980]">EXPOSURE</div>
                    <div className="text-base font-mono font-semibold text-[#141413] tabular-nums mt-0.5">
                      ${dossier.exposure_usd.toLocaleString()}
                    </div>
                  </div>
                  <div className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3">
                    <div className="font-mono text-[10px] text-[#8C8980] flex items-center gap-1">
                      <Blocks className="h-3 w-3 text-[#9A5B1A]" />
                      FINNEY ANCHOR
                    </div>
                    <div className="text-sm font-mono font-semibold text-[#141413] tabular-nums mt-1">
                      {dossier.bittensor_anchor?.block_number
                        ? `#${dossier.bittensor_anchor.block_number.toLocaleString()}`
                        : "Local UTC"}
                    </div>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2 pt-2">
                  <Link href={`/cases/${dossier.case_id}`} className="btn-primary !py-1.5 !px-3 !text-xs">
                    <ExternalLink className="h-3.5 w-3.5" />
                    Open Forensic Dossier
                  </Link>
                  <button
                    type="button"
                    onClick={() => result && downloadExecutivePdfCertificate(result)}
                    className="btn-secondary !py-1.5 !px-3 !text-xs"
                  >
                    <FileText className="h-3.5 w-3.5" />
                    Export PDF Certificate
                  </button>
                  <button
                    type="button"
                    onClick={handleDownloadDossier}
                    className="btn-secondary !py-1.5 !px-3 !text-xs"
                  >
                    <Download className="h-3.5 w-3.5" />
                    Download PQ JSON
                  </button>
                  <Link
                    href="/verify"
                    onClick={() =>
                      sessionStorage.setItem(
                        "themis_verify_dossier",
                        JSON.stringify(dossier, null, 2),
                      )
                    }
                    className="btn-secondary !py-1.5 !px-3 !text-xs"
                  >
                    <ShieldCheck className="h-3.5 w-3.5 text-[#16A34A]" />
                    Verify Offline
                  </Link>
                </div>
              </div>

              <SubnetTraceGrid trace={dossier.subnet_trace} />
            </>
          ) : (
            <div className="rounded-xl bg-white border border-[#E5E3DD] p-6 space-y-5">
              <div>
                <h3 className="font-editorial text-2xl text-[#141413]">
                  Ready across 8 Bittensor subnets.
                </h3>
                <p className="text-sm text-[#66645E] mt-1">
                  Select a scenario above or submit a custom shipment or cargo claim to inspect live
                  subnet traces, PDF/EXIF/dHash forensics, and NIST PQC seals.
                </p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {PIPELINE_SUBNETS.map((s) => (
                  <div
                    key={s.id}
                    className="rounded-lg bg-[#F8F7F4] border border-[#E5E3DD] p-3.5 flex items-center justify-between"
                  >
                    <div>
                      <span className="font-mono text-[10px] font-semibold text-[#9A5B1A]">
                        {s.id}
                      </span>
                      <p className="text-sm font-medium text-[#141413]">{s.name}</p>
                    </div>
                    <span className="text-xs text-[#8C8980]">{s.role}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
      )}
    </div>
  );
}
