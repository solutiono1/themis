"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  ShieldAlert,
  FileUp,
  Play,
  Download,
  ExternalLink,
  ShieldCheck,
  Lock,
  Cpu,
  Trash2,
  Loader2,
  Blocks,
  Sparkles,
} from "lucide-react";
import {
  auditClaim,
  auditShipment,
  listDemos,
  runDemo,
} from "@/lib/api";
import type {
  AttachmentInput,
  AuditResponse,
  ClaimAuditInput,
  DemoScenario,
  LineItemInput,
  ShipmentAuditInput,
  WorkflowType,
} from "@/lib/types";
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
  { id: "SN114", name: "SOMA / Bitts.io", role: "Context Compression" },
  { id: "SN28", name: "SayGM (Phala TEE)", role: "Multimodal Forensics" },
  { id: "SN4", name: "Targon", role: "Confidential Enclave" },
  { id: "SN64", name: "Chutes", role: "Line-Item & HS Audit" },
  { id: "SN22", name: "Desearch", role: "Web & Incident Check" },
  { id: "SN13", name: "Data Universe", role: "Social Adverse Media" },
  { id: "SN19", name: "Blockmachine", role: "Finney Block Anchor" },
  { id: "SN45", name: "AlphaRidge", role: "Corridor Disruption" },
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

export function WorkbenchClient() {
  const [workflow, setWorkflow] = useState<WorkflowType>("shipment_audit");
  const [shipment, setShipment] = useState<ShipmentAuditInput>(DEFAULT_SHIPMENT);
  const [claim, setClaim] = useState<ClaimAuditInput>(DEFAULT_CLAIM);
  const [demos, setDemos] = useState<DemoScenario[]>([]);
  const [running, setRunning] = useState(false);
  const [runningLabel, setRunningLabel] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AuditResponse | null>(null);

  useEffect(() => {
    listDemos()
      .then((res) => setDemos(res.demos))
      .catch(() => {
        // Backend may still be booting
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
    if (scenario.workflow === "shipment_audit") {
      setShipment(scenario.payload as ShipmentAuditInput);
    } else {
      setClaim(scenario.payload as ClaimAuditInput);
    }
    setRunning(true);
    setRunningLabel(`Running "${scenario.label}" across 8 Bittensor subnets...`);
    try {
      const res = await runDemo(scenario.id);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to run demo scenario.");
    } finally {
      setRunning(false);
      setRunningLabel(null);
    }
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setRunning(true);
    setRunningLabel(
      workflow === "shipment_audit"
        ? "Auditing Pre-Shipment & Customs Gate across 8 Bittensor subnets..."
        : "Adjudicating Cargo Damage Claim across 8 Bittensor subnets...",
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

  function handleSendToVerifier() {
    if (!result) return;
    sessionStorage.setItem("themis_verify_dossier", JSON.stringify(result.dossier, null, 2));
  }

  const dossier = result?.dossier;

  return (
    <div className="space-y-6">
      {/* Top Hero & One-Click Demos */}
      <section className="rounded-2xl bg-[#111827] border border-slate-800/90 p-5 sm:p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="space-y-1.5">
            <div className="flex items-center gap-2 text-xs font-mono text-sky-300 uppercase tracking-wider">
              <Cpu className="h-3.5 w-3.5" />
              <span>Multi-Subnet Decentralized Adjudication Pipeline</span>
            </div>
            <h1 className="text-xl sm:text-2xl font-semibold tracking-tight text-slate-50">
              Trade Compliance & Cargo Claim Command Workbench
            </h1>
            <p className="text-sm text-slate-400 max-w-3xl">
              Orchestrates <span className="text-slate-200 font-medium">8 Bittensor subnets</span>{" "}
              (Phala TEE forensics, confidential compute, live social & web corroboration, Finney
              block anchoring) and seals every verdict with hybrid{" "}
              <span className="font-mono text-sky-300">Ed25519 + NIST ML-DSA-65</span>.
            </p>
          </div>

          <div className="inline-flex p-1 rounded-xl bg-[#0B0F17] border border-slate-800 self-start">
            <button
              type="button"
              onClick={() => setWorkflow("shipment_audit")}
              className={`px-3.5 py-2 rounded-lg text-xs sm:text-sm font-medium transition-colors ${
                workflow === "shipment_audit"
                  ? "bg-sky-500/20 text-sky-200 border border-sky-500/40"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              Pre-Shipment & Customs Gate
            </button>
            <button
              type="button"
              onClick={() => setWorkflow("claim_audit")}
              className={`px-3.5 py-2 rounded-lg text-xs sm:text-sm font-medium transition-colors ${
                workflow === "claim_audit"
                  ? "bg-sky-500/20 text-sky-200 border border-sky-500/40"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              Cargo & Damage Claim Gate
            </button>
          </div>
        </div>

        {/* One-Click Demo Scenarios */}
        {demos.length > 0 && (
          <div className="mt-5 pt-4 border-t border-slate-800/80 flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 text-xs font-mono text-slate-400 mr-1">
              <Sparkles className="h-3.5 w-3.5 text-amber-400" />
              Instant Scenarios:
            </span>
            {demos.map((d) => (
              <button
                key={d.id}
                type="button"
                disabled={running}
                onClick={() => handleRunDemo(d)}
                className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium bg-[#0B0F17] hover:bg-slate-800 text-slate-200 border border-slate-700/80 hover:border-sky-500/50 transition-colors disabled:opacity-50"
              >
                <span
                  className={`h-2 w-2 rounded-full ${
                    d.expected_verdict === "APPROVE" ? "bg-emerald-400" : "bg-rose-400"
                  }`}
                />
                <span>{d.label}</span>
              </button>
            ))}
          </div>
        )}
      </section>

      {error && (
        <div className="rounded-xl bg-rose-500/10 border border-rose-500/40 px-4 py-3 text-sm text-rose-200 flex items-center gap-2.5">
          <ShieldAlert className="h-4 w-4 shrink-0 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Main Split Grid */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
        {/* Left: Intake Form (5 cols) */}
        <form
          onSubmit={handleSubmit}
          className="xl:col-span-5 rounded-2xl bg-[#111827] border border-slate-800/90 p-5 space-y-4"
        >
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <h2 className="text-sm font-semibold text-slate-100 uppercase tracking-wider font-mono">
              {workflow === "shipment_audit"
                ? "Workflow 1 · Pre-Shipment Intake"
                : "Workflow 2 · Cargo Claim Intake"}
            </h2>
            <span className="text-[11px] font-mono text-slate-400">PII-Protected</span>
          </div>

          {workflow === "shipment_audit" ? (
            <div className="space-y-3">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Supplier Name</span>
                  <input
                    required
                    value={shipment.supplier_name}
                    onChange={(e) => setShipment({ ...shipment, supplier_name: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Supplier Domain</span>
                  <input
                    value={shipment.supplier_domain || ""}
                    onChange={(e) => setShipment({ ...shipment, supplier_domain: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm font-mono text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Origin Country</span>
                  <input
                    required
                    value={shipment.origin_country}
                    onChange={(e) => setShipment({ ...shipment, origin_country: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm font-mono text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Origin Port</span>
                  <input
                    required
                    value={shipment.origin_port}
                    onChange={(e) => setShipment({ ...shipment, origin_port: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Destination Port</span>
                  <input
                    required
                    value={shipment.destination_port}
                    onChange={(e) => setShipment({ ...shipment, destination_port: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Shipment Date</span>
                  <input
                    type="date"
                    required
                    value={shipment.shipment_date}
                    onChange={(e) => setShipment({ ...shipment, shipment_date: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm font-mono text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Declared Value (USD)</span>
                  <input
                    type="number"
                    min={0}
                    step="0.01"
                    required
                    value={shipment.declared_value_usd}
                    onChange={(e) =>
                      setShipment({ ...shipment, declared_value_usd: Number(e.target.value) })
                    }
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm font-mono tabular-nums text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
              </div>

              <label className="block space-y-1">
                <span className="text-xs text-slate-400">
                  Commercial Invoice / Bill of Lading Text (TEE-Only)
                </span>
                <textarea
                  rows={3}
                  value={shipment.invoice_text || ""}
                  onChange={(e) => setShipment({ ...shipment, invoice_text: e.target.value })}
                  className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-xs font-mono text-slate-200 focus:border-sky-500 focus:outline-none"
                />
              </label>
            </div>
          ) : (
            <div className="space-y-3">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Claimant Name</span>
                  <input
                    required
                    value={claim.claimant_name}
                    onChange={(e) => setClaim({ ...claim, claimant_name: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Policy Number</span>
                  <input
                    required
                    value={claim.policy_number}
                    onChange={(e) => setClaim({ ...claim, policy_number: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm font-mono text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Repair / Salvage Vendor</span>
                  <input
                    value={claim.vendor_name || ""}
                    onChange={(e) => setClaim({ ...claim, vendor_name: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Incident Location</span>
                  <input
                    required
                    value={claim.incident_location}
                    onChange={(e) => setClaim({ ...claim, incident_location: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Incident Date</span>
                  <input
                    type="date"
                    required
                    value={claim.incident_date}
                    onChange={(e) => setClaim({ ...claim, incident_date: e.target.value })}
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm font-mono text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs text-slate-400">Claimed Amount (USD)</span>
                  <input
                    type="number"
                    min={0}
                    step="0.01"
                    required
                    value={claim.claimed_amount_usd}
                    onChange={(e) =>
                      setClaim({ ...claim, claimed_amount_usd: Number(e.target.value) })
                    }
                    className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm font-mono tabular-nums text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </label>
              </div>

              <label className="block space-y-1">
                <span className="text-xs text-slate-400">Claimed Cause</span>
                <input
                  required
                  value={claim.claimed_cause}
                  onChange={(e) => setClaim({ ...claim, claimed_cause: e.target.value })}
                  className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                />
              </label>

              <label className="block space-y-1">
                <span className="text-xs text-slate-400">Claim Narrative & Repair Quote (TEE-Only)</span>
                <textarea
                  rows={3}
                  value={claim.claim_narrative || ""}
                  onChange={(e) => setClaim({ ...claim, claim_narrative: e.target.value })}
                  className="w-full rounded-lg bg-[#0B0F17] border border-slate-700/80 px-3 py-2 text-xs font-mono text-slate-200 focus:border-sky-500 focus:outline-none"
                />
              </label>
            </div>
          )}

          {/* Compact Line-Item Editor */}
          <div className="space-y-2 pt-2 border-t border-slate-800/80">
            <span className="text-xs font-mono text-slate-400 uppercase">
              Line Items ({currentLineItems.length})
            </span>
            <div className="space-y-2">
              {currentLineItems.map((li, i) => (
                <div
                  key={i}
                  className="rounded-lg bg-[#0B0F17] border border-slate-800 p-2.5 grid grid-cols-12 gap-2 text-xs"
                >
                  <input
                    value={li.description}
                    onChange={(e) => updateLineItem(i, { description: e.target.value })}
                    placeholder="Description"
                    className="col-span-7 bg-transparent border-b border-slate-800 pb-1 text-slate-200 focus:border-sky-500 focus:outline-none"
                  />
                  <input
                    value={li.hs_code}
                    onChange={(e) => updateLineItem(i, { hs_code: e.target.value })}
                    placeholder="HS Code"
                    className="col-span-5 bg-transparent border-b border-slate-800 pb-1 font-mono text-slate-300 focus:border-sky-500 focus:outline-none"
                  />
                  <input
                    type="number"
                    min={1}
                    value={li.quantity}
                    onChange={(e) => updateLineItem(i, { quantity: Number(e.target.value) })}
                    className="col-span-3 bg-slate-900/70 rounded px-2 py-1 font-mono text-slate-200"
                    title="Qty"
                  />
                  <input
                    type="number"
                    min={0}
                    value={li.unit_price_usd}
                    onChange={(e) => updateLineItem(i, { unit_price_usd: Number(e.target.value) })}
                    className="col-span-4 bg-slate-900/70 rounded px-2 py-1 font-mono text-slate-200"
                    title="Unit Price USD"
                  />
                  <input
                    type="number"
                    min={0}
                    value={li.declared_total_usd}
                    onChange={(e) =>
                      updateLineItem(i, { declared_total_usd: Number(e.target.value) })
                    }
                    className="col-span-5 bg-slate-900/70 rounded px-2 py-1 font-mono text-sky-300"
                    title="Declared Total USD"
                  />
                </div>
              ))}
            </div>
          </div>

          {/* Evidence Upload */}
          <div className="space-y-2 pt-2 border-t border-slate-800/80">
            <label className="flex items-center justify-between cursor-pointer rounded-xl border border-dashed border-slate-700 hover:border-sky-500/60 bg-[#0B0F17] px-3.5 py-3 transition-colors">
              <div className="flex items-center gap-2.5 text-xs text-slate-300">
                <FileUp className="h-4 w-4 text-sky-400" />
                <span>Attach damage photos, BoL, or invoice (PNG/JPG/PDF, max 10 MB)</span>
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
                    className="flex items-center justify-between text-xs bg-[#0B0F17] border border-slate-800 rounded-lg px-3 py-1.5"
                  >
                    <span className="truncate font-mono text-slate-300">
                      {att.filename}{" "}
                      <span className="text-slate-500">({att.role})</span>
                    </span>
                    <button
                      type="button"
                      onClick={() =>
                        setCurrentAttachments(currentAttachments.filter((_, i) => i !== idx))
                      }
                      className="text-slate-500 hover:text-rose-400"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Security Policy Toggles */}
          <div className="grid grid-cols-2 gap-2.5 pt-2 border-t border-slate-800/80">
            <label className="flex items-center gap-2 text-xs text-slate-300 bg-[#0B0F17] border border-slate-800 rounded-lg px-3 py-2 cursor-pointer">
              <input
                type="checkbox"
                checked={workflow === "shipment_audit" ? shipment.enforce_tee : claim.enforce_tee}
                onChange={(e) =>
                  workflow === "shipment_audit"
                    ? setShipment({ ...shipment, enforce_tee: e.target.checked })
                    : setClaim({ ...claim, enforce_tee: e.target.checked })
                }
                className="accent-sky-500"
              />
              <Lock className="h-3.5 w-3.5 text-sky-400" />
              <span>Enforce TEE Only</span>
            </label>
            <label className="flex items-center gap-2 text-xs text-slate-300 bg-[#0B0F17] border border-slate-800 rounded-lg px-3 py-2 cursor-pointer">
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
                className="accent-sky-500"
              />
              <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
              <span>ML-KEM-768 Vault</span>
            </label>
          </div>

          <button
            type="submit"
            disabled={running}
            className="w-full flex items-center justify-center gap-2 rounded-xl bg-sky-500 hover:bg-sky-400 text-slate-950 font-semibold text-sm py-2.5 px-4 transition-colors disabled:opacity-50"
          >
            {running ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Executing Bittensor Pipeline...</span>
              </>
            ) : (
              <>
                <Play className="h-4 w-4" />
                <span>Run 8-Subnet Audit & PQ Seal</span>
              </>
            )}
          </button>
        </form>

        {/* Right: Live Pipeline Trace & Verdict (7 cols) */}
        <div className="xl:col-span-7 space-y-4">
          {running ? (
            <div className="rounded-2xl bg-[#111827] border border-sky-500/30 p-6 space-y-4">
              <div className="flex items-center gap-3">
                <Loader2 className="h-5 w-5 text-sky-400 animate-spin" />
                <div>
                  <h3 className="text-sm font-semibold text-slate-100">
                    {runningLabel || "Orchestrating Bittensor Subnets..."}
                  </h3>
                  <p className="text-xs text-slate-400">
                    Querying live TEE enclaves, OSINT streams, and Finney RPC in parallel.
                  </p>
                </div>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                {PIPELINE_SUBNETS.map((s) => (
                  <div
                    key={s.id}
                    className="rounded-xl bg-[#0B0F17] border border-slate-800 p-3 animate-pulse"
                  >
                    <span className="font-mono text-xs text-sky-300">{s.id}</span>
                    <p className="text-xs font-medium text-slate-200 mt-1">{s.name}</p>
                    <p className="text-[11px] text-slate-500">{s.role}</p>
                  </div>
                ))}
              </div>
            </div>
          ) : dossier ? (
            <>
              {/* Executive Verdict Card */}
              <div className="rounded-2xl bg-[#111827] border border-slate-800/90 p-5 space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="font-mono text-xs text-slate-400">{dossier.case_id}</span>
                      <VerdictBadge verdict={dossier.verdict} />
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-mono bg-emerald-500/10 text-emerald-300 border border-emerald-500/30">
                        <ShieldCheck className="h-3 w-3" />
                        PQ-SEALED ({dossier.signature.algorithm})
                      </span>
                    </div>
                    <h2 className="text-lg font-semibold text-slate-50">{dossier.title}</h2>
                  </div>

                  <div className="text-left sm:text-right">
                    <div className="text-xs font-mono text-slate-400 uppercase">Risk Score</div>
                    <div
                      className={`text-3xl font-mono font-bold tabular-nums ${
                        dossier.risk_score >= 60
                          ? "text-rose-400"
                          : dossier.risk_score >= 35
                            ? "text-amber-300"
                            : "text-emerald-400"
                      }`}
                    >
                      {dossier.risk_score}
                      <span className="text-sm text-slate-500 font-normal">/100</span>
                    </div>
                  </div>
                </div>

                {/* Telemetry Strip */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-3 border-t border-slate-800/80">
                  <div className="rounded-xl bg-[#0B0F17] border border-slate-800 p-3">
                    <div className="text-[11px] font-mono text-slate-400">LIVE SUBNETS</div>
                    <div className="text-lg font-mono font-semibold text-emerald-300 tabular-nums mt-0.5">
                      {dossier.telemetry.live_subnets_count} / {dossier.subnet_trace.length}
                    </div>
                  </div>
                  <div className="rounded-xl bg-[#0B0F17] border border-slate-800 p-3">
                    <div className="text-[11px] font-mono text-slate-400">COMPUTE SAVINGS</div>
                    <div className="text-lg font-mono font-semibold text-sky-300 tabular-nums mt-0.5">
                      {dossier.telemetry.savings_pct}%
                    </div>
                    <div className="text-[11px] font-mono text-slate-500">
                      ${dossier.telemetry.themis_subnet_usd.toFixed(3)} vs $
                      {dossier.telemetry.web2_baseline_usd.toFixed(2)}
                    </div>
                  </div>
                  <div className="rounded-xl bg-[#0B0F17] border border-slate-800 p-3">
                    <div className="text-[11px] font-mono text-slate-400">EXPOSURE / PREVENTED</div>
                    <div className="text-lg font-mono font-semibold text-slate-100 tabular-nums mt-0.5">
                      ${dossier.exposure_usd.toLocaleString()}
                    </div>
                    <div className="text-[11px] font-mono text-slate-500">
                      {dossier.fraud_prevented_usd > 0 ? "Blocked / Escalated" : "Cleared"}
                    </div>
                  </div>
                  <div className="rounded-xl bg-[#0B0F17] border border-slate-800 p-3">
                    <div className="text-[11px] font-mono text-slate-400 flex items-center gap-1">
                      <Blocks className="h-3 w-3 text-sky-400" />
                      FINNEY ANCHOR
                    </div>
                    <div className="text-sm font-mono font-semibold text-slate-100 tabular-nums mt-1">
                      {dossier.bittensor_anchor?.block_number
                        ? `#${dossier.bittensor_anchor.block_number.toLocaleString()}`
                        : "Local UTC"}
                    </div>
                    <div className="text-[11px] font-mono text-slate-500 truncate">
                      {dossier.telemetry.total_latency_ms}ms total
                    </div>
                  </div>
                </div>

                {/* Action Bar */}
                <div className="flex flex-wrap items-center gap-2 pt-2">
                  <Link
                    href={`/cases/${dossier.case_id}`}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-sky-500/15 hover:bg-sky-500/25 text-sky-200 border border-sky-500/30 transition-colors"
                  >
                    <ExternalLink className="h-3.5 w-3.5" />
                    Open Forensic Dossier
                  </Link>
                  <button
                    type="button"
                    onClick={handleDownloadDossier}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-colors"
                  >
                    <Download className="h-3.5 w-3.5" />
                    Download PQ JSON
                  </button>
                  <Link
                    href="/verify"
                    onClick={handleSendToVerifier}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-200 border border-emerald-500/30 transition-colors"
                  >
                    <ShieldCheck className="h-3.5 w-3.5" />
                    Verify Offline in Browser
                  </Link>
                </div>
              </div>

              {/* 8-Subnet Trace Grid */}
              <SubnetTraceGrid trace={dossier.subnet_trace} />
            </>
          ) : (
            <div className="rounded-2xl bg-[#111827] border border-slate-800/90 p-6 space-y-5">
              <div>
                <h3 className="text-base font-semibold text-slate-100">
                  Ready to Adjudicate Across 8 Bittensor Subnets
                </h3>
                <p className="text-sm text-slate-400 mt-1">
                  Pick an <span className="text-slate-200">Instant Scenario</span> above or submit
                  custom shipment/claim records on the left to inspect live multi-subnet traces,
                  Finney block anchoring, and NIST post-quantum signatures.
                </p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {PIPELINE_SUBNETS.map((s) => (
                  <div
                    key={s.id}
                    className="rounded-xl bg-[#0B0F17] border border-slate-800/80 p-3.5 flex items-center justify-between"
                  >
                    <div>
                      <span className="font-mono text-xs text-sky-300">{s.id}</span>
                      <p className="text-sm font-medium text-slate-200">{s.name}</p>
                    </div>
                    <span className="text-xs text-slate-500">{s.role}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
