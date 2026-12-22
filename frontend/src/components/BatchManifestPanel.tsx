"use client";

import { useState } from "react";
import { FileSpreadsheet, Upload, ArrowRight, Loader2, ShieldAlert } from "lucide-react";
import { screenBatchCsv, type BatchManifestResult, type BatchManifestRow } from "@/lib/api";
import { VerdictBadge } from "./VerdictBadge";

const SAMPLE_MANIFEST_CSV = `case_ref,supplier_name,supplier_domain,origin_country,origin_port,destination_port,hs_code,description,declared_value_usd
MSCU-44101,Shenzhen Nova Optics Co.,novaoptics-example.com,CN,Yantian,Rotterdam,9031.49,Industrial Optical Inspection Sensors,42500
MSCU-44102,Apex Quick-Export Offshore Ltd,apex-fast-cargo.xyz,CN,Ningbo,Hamburg,8507.60,High-Density Lithium Battery Packs,188000
MSCU-44103,Nordic Precision Valves AB,nordicvalves.se,SE,Gothenburg,Newark,8481.80,Stainless Industrial Flow Valves,61200
MSCU-44104,Delta Compute Components,gmail.com,HK,Hong Kong,Los Angeles,8542.31,AI Accelerator GPU Modules,312000
MSCU-44105,Pacific Cold-Chain Textiles,pacifictextiles.jp,JP,Yokohama,Long Beach,6109.10,Thermal Insulated Uniforms,28400
MSCU-44106,RedSea Rapid Freight Trading,rapidfreight.top,AE,Aden / Red Sea,Piraeus,8806.22,Autonomous Drone Flight Controllers,145000`;

export function BatchManifestPanel({
  onSelectForDeepAudit,
}: {
  onSelectForDeepAudit: (row: BatchManifestRow) => void;
}) {
  const [csvText, setCsvText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<BatchManifestResult | null>(null);

  async function runScreening(text: string) {
    if (!text.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const res = await screenBatchCsv(text);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Batch CSV screening failed.");
    } finally {
      setLoading(false);
    }
  }

  function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const text = String(reader.result || "");
      setCsvText(text);
      void runScreening(text);
    };
    reader.readAsText(file);
    e.target.value = "";
  }

  return (
    <div className="space-y-5">
      <div className="rounded-xl bg-white border border-[#E5E3DD] p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="font-mono text-[11px] font-semibold uppercase tracking-wider text-[#141413]">
              Vessel Manifest Batch Screening (Up to 100 Containers)
            </h2>
            <p className="text-xs text-[#66645E] mt-1">
              Screen an entire shipment manifest CSV for controlled HS codes, shell domains, value
              anomalies, and corridor risks, then escalate flagged rows to full 8-subnet PQC audit.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <button
              type="button"
              disabled={loading}
              onClick={() => {
                setCsvText(SAMPLE_MANIFEST_CSV);
                void runScreening(SAMPLE_MANIFEST_CSV);
              }}
              className="btn-primary !py-2 !px-3.5 !text-xs"
            >
              {loading ? (
                <Loader2 className="h-3.5 w-3.5 animate-spin" />
              ) : (
                <FileSpreadsheet className="h-3.5 w-3.5" />
              )}
              <span>Screen Sample 6-Container Manifest</span>
            </button>

            <label className="btn-secondary !py-2 !px-3.5 !text-xs cursor-pointer">
              <Upload className="h-3.5 w-3.5" />
              <span>Upload CSV</span>
              <input
                type="file"
                accept=".csv,text/csv"
                onChange={handleFileUpload}
                className="hidden"
              />
            </label>
          </div>
        </div>

        <textarea
          rows={4}
          value={csvText}
          onChange={(e) => setCsvText(e.target.value)}
          placeholder="Paste CSV with headers: case_ref,supplier_name,supplier_domain,origin_country,origin_port,destination_port,hs_code,description,declared_value_usd"
          className="w-full rounded-md bg-[#F8F7F4] border border-[#D8D5CD] px-3 py-2 font-mono text-[11px] text-[#141413] focus:border-[#141413] focus:outline-none"
        />

        {csvText.trim() && (
          <div className="flex justify-end">
            <button
              type="button"
              disabled={loading}
              onClick={() => void runScreening(csvText)}
              className="btn-secondary !py-1.5 !px-3.5 !text-xs"
            >
              {loading ? "Screening..." : "Re-Run Batch Screening"}
            </button>
          </div>
        )}
      </div>

      {error && (
        <div className="rounded-xl bg-[#FEF2F2] border border-[#FECACA] p-4 text-xs text-[#991B1B] flex items-center gap-2">
          <ShieldAlert className="h-4 w-4 shrink-0 text-[#DC2626]" />
          <span>{error}</span>
        </div>
      )}

      {result && (
        <div className="space-y-4">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            <div className="rounded-xl bg-white border border-[#E5E3DD] p-4">
              <div className="font-mono text-[10px] uppercase text-[#8C8980]">Containers</div>
              <div className="font-editorial text-3xl text-[#141413] mt-1 tabular-nums">
                {result.total_rows}
              </div>
            </div>
            <div className="rounded-xl bg-white border border-[#E5E3DD] p-4">
              <div className="font-mono text-[10px] uppercase text-[#DC2626]">Rejected / Hold</div>
              <div className="font-editorial text-3xl text-[#DC2626] mt-1 tabular-nums">
                {result.reject_count + result.hold_count}
              </div>
            </div>
            <div className="rounded-xl bg-white border border-[#E5E3DD] p-4">
              <div className="font-mono text-[10px] uppercase text-[#16A34A]">Cleared</div>
              <div className="font-editorial text-3xl text-[#16A34A] mt-1 tabular-nums">
                {result.approve_count}
              </div>
            </div>
            <div className="rounded-xl bg-white border border-[#E5E3DD] p-4">
              <div className="font-mono text-[10px] uppercase text-[#8C8980]">Flagged Exposure</div>
              <div className="font-editorial text-3xl text-[#141413] mt-1 tabular-nums">
                ${result.flagged_exposure_usd.toLocaleString()}
              </div>
            </div>
          </div>

          <div className="rounded-xl bg-white border border-[#E5E3DD] overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-[#E5E3DD] bg-[#F8F7F4] font-mono text-[10px] uppercase tracking-wider text-[#8C8980]">
                    <th className="py-3 px-4">Container</th>
                    <th className="py-3 px-4">Supplier &amp; Corridor</th>
                    <th className="py-3 px-4">HS &amp; Value</th>
                    <th className="py-3 px-4">Risk</th>
                    <th className="py-3 px-4">Verdict</th>
                    <th className="py-3 px-4 text-right">Escalate</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E5E3DD] text-xs">
                  {result.rows.map((row) => (
                    <tr key={`${row.row_number}-${row.case_ref}`} className="hover:bg-[#F8F7F4]/70">
                      <td className="py-3 px-4 font-mono font-semibold text-[#9A5B1A] whitespace-nowrap">
                        {row.case_ref}
                      </td>
                      <td className="py-3 px-4">
                        <div className="font-medium text-[#141413]">{row.supplier_name}</div>
                        <div className="font-mono text-[10px] text-[#66645E] mt-0.5">
                          {row.origin_port} -&gt; {row.destination_port} ({row.supplier_domain || "no domain"})
                        </div>
                        {row.flags.length > 0 && (
                          <div className="text-[11px] text-[#991B1B] mt-1">
                            {row.flags[0]}
                          </div>
                        )}
                      </td>
                      <td className="py-3 px-4 font-mono whitespace-nowrap">
                        <div className="text-[#141413]">${row.declared_value_usd.toLocaleString()}</div>
                        <div className="text-[10px] text-[#8C8980]">HS {row.hs_code || "MISSING"}</div>
                      </td>
                      <td className="py-3 px-4 font-mono font-semibold tabular-nums">
                        {row.risk_score}/100
                      </td>
                      <td className="py-3 px-4 whitespace-nowrap">
                        <VerdictBadge verdict={row.verdict} />
                      </td>
                      <td className="py-3 px-4 text-right whitespace-nowrap">
                        <button
                          type="button"
                          onClick={() => onSelectForDeepAudit(row)}
                          className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-md border border-[#D8D5CD] bg-white font-mono text-[11px] font-medium text-[#141413] hover:border-[#141413] transition-colors"
                        >
                          <span>Deep Audit</span>
                          <ArrowRight className="h-3 w-3" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
