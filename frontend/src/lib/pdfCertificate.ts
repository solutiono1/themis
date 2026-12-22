"use client";

import { jsPDF } from "jspdf";
import type { AuditResponse } from "./types";

function verdictColor(verdict: string): [number, number, number] {
  if (verdict === "APPROVE") return [22, 163, 74];
  if (verdict === "HOLD_FOR_REVIEW") return [217, 119, 6];
  return [220, 38, 38];
}

export function downloadExecutivePdfCertificate(data: AuditResponse): void {
  const { dossier, vault_envelope: vault } = data;
  const doc = new jsPDF({ orientation: "portrait", unit: "mm", format: "a4" });
  const pageW = doc.internal.pageSize.getWidth();
  const margin = 16;
  const contentW = pageW - margin * 2;
  let y = 16;

  // Top dark obsidian header bar
  doc.setFillColor(20, 20, 19);
  doc.rect(0, 0, pageW, 28, "F");

  doc.setTextColor(245, 244, 241);
  doc.setFont("helvetica", "bold");
  doc.setFontSize(14);
  doc.text("THEMIS", margin, 12);

  doc.setFont("helvetica", "normal");
  doc.setFontSize(8.5);
  doc.setTextColor(198, 123, 40);
  doc.text(dossier.is_demo
      ? "DEMO ONLY - NOT A REAL AUDIT"
      : "POST-QUANTUM FORENSIC AUDIT CERTIFICATE", margin, 18.5);

  doc.setTextColor(210, 208, 200);
  doc.setFont("courier", "normal");
  doc.setFontSize(8);
  doc.text(`CASE ID: ${dossier.case_id}`, pageW - margin, 12, { align: "right" });
  doc.text(`SEALED: ${dossier.created_at}`, pageW - margin, 18.5, { align: "right" });

  y = 36;

  // Subject & Verdict box
  doc.setFillColor(248, 247, 244);
  doc.setDrawColor(229, 227, 221);
  doc.roundedRect(margin, y, contentW, 26, 2, 2, "FD");

  const workflowLabel =
    dossier.workflow === "shipment_audit"
      ? "WORKFLOW 1: PRE-SHIPMENT & CUSTOMS GATE"
      : "WORKFLOW 2: CARGO & DAMAGE CLAIM ADJUDICATION";

  doc.setFont("courier", "bold");
  doc.setFontSize(7.5);
  doc.setTextColor(140, 137, 128);
  doc.text(workflowLabel, margin + 5, y + 6.5);

  doc.setFont("helvetica", "bold");
  doc.setFontSize(12);
  doc.setTextColor(20, 20, 19);
  const titleLines = doc.splitTextToSize(dossier.title, contentW - 56);
  doc.text(titleLines[0] || dossier.title, margin + 5, y + 14);

  doc.setFont("helvetica", "normal");
  doc.setFontSize(8.5);
  doc.setTextColor(102, 100, 94);
  doc.text(
    `Exposure: $${dossier.exposure_usd.toLocaleString()} USD   |   Compute Cost: $${dossier.telemetry.themis_subnet_usd.toFixed(3)} vs $${dossier.telemetry.web2_baseline_usd.toFixed(2)} Web2 (${dossier.telemetry.savings_pct}% saved)`,
    margin + 5,
    y + 21,
  );

  // Verdict badge on right
  const [vr, vg, vb] = verdictColor(dossier.verdict);
  doc.setFillColor(vr, vg, vb);
  doc.roundedRect(pageW - margin - 46, y + 4.5, 42, 8, 1.5, 1.5, "F");
  doc.setFont("courier", "bold");
  doc.setFontSize(7.5);
  doc.setTextColor(255, 255, 255);
  doc.text(dossier.verdict.replace(/_/g, " "), pageW - margin - 25, y + 9.7, {
    align: "center",
  });

  doc.setFont("helvetica", "bold");
  doc.setFontSize(13);
  doc.setTextColor(vr, vg, vb);
  doc.text(`RISK ${dossier.risk_score}/100`, pageW - margin - 25, y + 20.5, {
    align: "center",
  });

  y += 33;

  // Section 1: Forensic & Risk Flags
  doc.setFont("courier", "bold");
  doc.setFontSize(8.5);
  doc.setTextColor(20, 20, 19);
  doc.text("1. FORENSIC FINDINGS & RISK FLAGS", margin, y);
  doc.setDrawColor(229, 227, 221);
  doc.line(margin, y + 2, pageW - margin, y + 2);
  y += 7;

  const flags = dossier.flags.length > 0 ? dossier.flags.slice(0, 8) : ["No material fraud or compliance flags triggered."];
  doc.setFont("helvetica", "normal");
  doc.setFontSize(8.5);
  doc.setTextColor(61, 59, 55);
  for (const flag of flags) {
    const wrapped = doc.splitTextToSize(`- ${flag}`, contentW - 4);
    for (const line of wrapped) {
      if (y > 145) break;
      doc.text(line, margin + 2, y);
      y += 4.3;
    }
  }

  // Perceptual dHash duplicate check note
  const dups = dossier.artifact_forensics?.duplicate_matches ?? [];
  if (dups.length > 0 && y < 148) {
    doc.setFont("courier", "bold");
    doc.setFontSize(8);
    doc.setTextColor(220, 38, 38);
    doc.text(
      `PERCEPTUAL dHash ALERT: ${dups.length} cross-case duplicate media match(es) detected (prior case ${dups[0].matched_case_id}).`,
      margin + 2,
      y + 1,
    );
    y += 6;
  }

  y = Math.max(y + 4, 118);

  // Section 2: Bittensor Multi-Subnet Orchestration
  doc.setFont("courier", "bold");
  doc.setFontSize(8.5);
  doc.setTextColor(20, 20, 19);
  doc.text(
    `2. BITTENSOR MULTI-SUBNET TRACE (${dossier.telemetry.live_subnets_count}/${dossier.subnet_trace.length} LIVE)`,
    margin,
    y,
  );
  doc.line(margin, y + 2, pageW - margin, y + 2);
  y += 7;

  doc.setFont("courier", "normal");
  doc.setFontSize(7.5);
  for (const sub of dossier.subnet_trace.slice(0, 8)) {
    const modeTag = sub.mode.toUpperCase().padEnd(9, " ");
    const line = `${sub.subnet_id.padEnd(6, " ")} ${sub.subnet_name.slice(0, 18).padEnd(19, " ")} [${modeTag}] Risk ${String(Math.round(sub.risk_signal * 100)).padStart(3, " ")}/100  ${sub.latency_ms}ms`;
    doc.setTextColor(sub.mode === "live" ? 22 : 102, sub.mode === "live" ? 130 : 100, sub.mode === "live" ? 64 : 94);
    doc.text(line, margin + 2, y);
    y += 4.4;
  }

  y += 4;

  // Section 3: On-Chain Anchor & Post-Quantum Cryptographic Seal
  doc.setFont("courier", "bold");
  doc.setFontSize(8.5);
  doc.setTextColor(20, 20, 19);
  doc.text("3. POST-QUANTUM SEAL & BITTENSOR FINNEY ANCHOR", margin, y);
  doc.line(margin, y + 2, pageW - margin, y + 2);
  y += 6;

  doc.setFillColor(248, 247, 244);
  doc.setDrawColor(229, 227, 221);
  doc.roundedRect(margin, y, contentW, 52, 2, 2, "FD");

  const sig = dossier.signature;
  const anchor = dossier.bittensor_anchor;
  const sealLines = [
    `Signature Suite : ${sig.algorithm} (${sig.nist_standard})`,
    `Vault Encryption: ${vault ? `${vault.kem_algorithm} + ${vault.aead_algorithm}` : "Disabled for this dossier"}`,
    `Finney Anchor   : Block #${anchor?.block_number ?? "Fallback"} (${anchor?.subnet ?? "SN19 Blockmachine"})`,
    `State Root      : ${(anchor?.state_root || "N/A").slice(0, 62)}`,
    `Canonical SHA256: ${sig.payload_sha256}`,
    `Ed25519 Sig     : ${sig.ed25519_sig_b64.slice(0, 56)}...`,
    `ML-DSA-65 Sig   : ${sig.ml_dsa_65_sig_b64.slice(0, 56)}...`,
    `Verify Offline  : Upload ${dossier.case_id}-pq-dossier.json at /verify (0 backend calls)`,
  ];

  doc.setFont("courier", "normal");
  doc.setFontSize(7.4);
  doc.setTextColor(35, 34, 32);
  let sy = y + 6.5;
  for (const sLine of sealLines) {
    doc.text(sLine, margin + 4, sy);
    sy += 5.7;
  }

  // Footer
  doc.setFont("helvetica", "normal");
  doc.setFontSize(7.5);
  doc.setTextColor(140, 137, 128);
  doc.text(
    "Generated locally by Themis Verification Engine. Cryptographic authenticity is verifiable offline via RFC-8785 + NIST FIPS 204.",
    pageW / 2,
    286,
    { align: "center" },
  );

  doc.save(`${dossier.case_id}-themis-certificate.pdf`);
}
