"use client";

import { useEffect, useState } from "react";
import {
  ShieldCheck,
  ShieldX,
  Upload,
  Zap,
  RotateCcw,
  Server,
  CheckCircle2,
  XCircle,
} from "lucide-react";
import { verifyOnServer } from "@/lib/api";
import { verifyDossierClientSide } from "@/lib/pqcVerify";
import type { VerifyResponse } from "@/lib/types";

export default function VerifyPage() {
  const [rawJson, setRawJson] = useState("");
  const [originalJson, setOriginalJson] = useState<string | null>(null);
  const [result, setResult] = useState<VerifyResponse | null>(null);
  const [serverResult, setServerResult] = useState<VerifyResponse | null>(null);
  const [parseError, setParseError] = useState<string | null>(null);
  const [verifying, setVerifying] = useState(false);

  async function runClientVerify(text: string) {
    setParseError(null);
    setServerResult(null);
    if (!text.trim()) {
      setResult(null);
      return;
    }
    setVerifying(true);
    try {
      const parsed = JSON.parse(text) as Record<string, unknown>;
      const res = await verifyDossierClientSide(parsed);
      setResult(res);
    } catch (err) {
      setResult(null);
      setParseError(err instanceof Error ? err.message : "Invalid JSON payload.");
    } finally {
      setVerifying(false);
    }
  }

  useEffect(() => {
    let active = true;
    const cached = sessionStorage.getItem("themis_verify_dossier");
    if (!cached) return;

    Promise.resolve()
      .then(async () => {
        if (!active) return;
        setRawJson(cached);
        setOriginalJson(cached);
        const parsed = JSON.parse(cached) as Record<string, unknown>;
        const res = await verifyDossierClientSide(parsed);
        if (active) setResult(res);
      })
      .catch((err) => {
        if (active) {
          setParseError(err instanceof Error ? err.message : "Invalid cached dossier JSON.");
        }
      });

    return () => {
      active = false;
    };
  }, []);

  function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const text = String(reader.result || "");
      setRawJson(text);
      setOriginalJson(text);
      void runClientVerify(text);
    };
    reader.readAsText(file);
    e.target.value = "";
  }

  function handleSimulateTamper() {
    if (!rawJson.trim()) return;
    try {
      const obj = JSON.parse(rawJson) as Record<string, unknown>;
      if (!originalJson) setOriginalJson(rawJson);
      const currentScore = Number(obj.risk_score ?? 50);
      obj.risk_score = currentScore === 1 ? 99 : 1;
      obj.verdict = obj.verdict === "APPROVE" ? "REJECT" : "APPROVE";
      const mutated = JSON.stringify(obj, null, 2);
      setRawJson(mutated);
      void runClientVerify(mutated);
    } catch {
      setParseError("Cannot simulate tamper on invalid JSON.");
    }
  }

  function handleRestore() {
    if (!originalJson) return;
    setRawJson(originalJson);
    void runClientVerify(originalJson);
  }

  async function handleServerCrossCheck() {
    if (!rawJson.trim()) return;
    setParseError(null);
    try {
      const parsed = JSON.parse(rawJson) as Record<string, unknown>;
      const res = await verifyOnServer(parsed);
      setServerResult(res);
    } catch (err) {
      setParseError(err instanceof Error ? err.message : "Server verification failed.");
    }
  }

  return (
    <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <div>
        <p className="font-mono text-[10px] uppercase tracking-[0.12em] text-[#8C8980]">
          Zero-Trust Client-Side Cryptography · FIPS 204
        </p>
        <h1 className="font-editorial text-4xl sm:text-5xl text-[#141413] mt-1">
          Offline Post-Quantum Verifier
        </h1>
        <p className="text-sm text-[#66645E] max-w-2xl mt-2">
          Verifies canonical <span className="font-mono text-[#141413]">SHA-256</span>,{" "}
          <span className="font-mono text-[#141413]">Ed25519</span>, and{" "}
          <span className="font-mono text-[#141413]">NIST ML-DSA-65</span> directly inside your
          browser without calling the backend.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <div className="lg:col-span-7 rounded-xl bg-white border border-[#E5E3DD] p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <label className="btn-secondary !py-1.5 !px-3 !text-xs cursor-pointer">
              <Upload className="h-3.5 w-3.5 text-[#9A5B1A]" />
              Upload Dossier `.json`
              <input
                type="file"
                accept=".json,application/json"
                onChange={handleFileUpload}
                className="hidden"
              />
            </label>

            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={!rawJson.trim()}
                onClick={handleSimulateTamper}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-[#FFFBEB] hover:bg-[#FEF3C7] text-[#B45309] border border-[#FDE68A] disabled:opacity-40 transition-colors"
              >
                <Zap className="h-3.5 w-3.5" />
                Simulate 1-Field Tamper
              </button>
              {originalJson && (
                <button
                  type="button"
                  onClick={handleRestore}
                  className="btn-secondary !py-1.5 !px-3 !text-xs"
                >
                  <RotateCcw className="h-3.5 w-3.5" />
                  Restore
                </button>
              )}
            </div>
          </div>

          <textarea
            rows={16}
            value={rawJson}
            onChange={(e) => setRawJson(e.target.value)}
            placeholder='Paste a Themis PQ-signed dossier JSON here (or click "Verify Offline" from any audited case)...'
            className="w-full rounded-lg bg-[#F8F7F4] border border-[#D8D5CD] p-3.5 text-xs font-mono text-[#141413] placeholder:text-[#8C8980] focus:border-[#141413] focus:outline-none"
          />

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              disabled={!rawJson.trim() || verifying}
              onClick={() => runClientVerify(rawJson)}
              className="btn-primary disabled:opacity-50"
            >
              <ShieldCheck className="h-4 w-4" />
              Verify Locally in Browser
            </button>
            <button
              type="button"
              disabled={!rawJson.trim()}
              onClick={handleServerCrossCheck}
              className="btn-secondary disabled:opacity-50"
            >
              <Server className="h-3.5 w-3.5" />
              Cross-Check with Backend
            </button>
          </div>

          {parseError && (
            <div className="rounded-lg bg-[#FEF2F2] border border-[#FECACA] p-3 text-xs font-mono text-[#991B1B]">
              {parseError}
            </div>
          )}
        </div>

        <div className="lg:col-span-5 space-y-4">
          {result ? (
            <div
              className={`rounded-xl p-6 border space-y-5 ${
                result.valid
                  ? "bg-[#ECFDF3] border-[#BBF7D0]"
                  : "bg-[#FEF2F2] border-[#FECACA]"
              }`}
            >
              <div className="flex items-center gap-3">
                {result.valid ? (
                  <ShieldCheck className="h-8 w-8 text-[#16A34A] shrink-0" />
                ) : (
                  <ShieldX className="h-8 w-8 text-[#DC2626] shrink-0" />
                )}
                <div>
                  <div className="font-mono text-[10px] uppercase tracking-wider text-[#66645E]">
                    Browser Verification Verdict
                  </div>
                  <h2
                    className={`font-editorial text-2xl ${
                      result.valid ? "text-[#15803D]" : "text-[#B91C1C]"
                    }`}
                  >
                    {result.valid
                      ? "PQ-Verified · Authentic Seal"
                      : result.sha256_match && result.ed25519_valid && result.ml_dsa_65_valid
                        ? "Unknown Signer · Not Verified"
                        : "Tampered · Invalid Seal"}
                  </h2>
                </div>
              </div>

              <div className="space-y-2 text-xs font-mono">
                <CheckRow label="Canonical JSON SHA-256" ok={result.sha256_match} />
                <CheckRow label="Classical Ed25519 Signature" ok={result.ed25519_valid} />
                <CheckRow label="NIST ML-DSA-65 (FIPS 204)" ok={result.ml_dsa_65_valid} />
                <CheckRow label="Trusted Themis Signing Key" ok={result.key_trusted} />
              </div>

              {result.computed_sha256 && (
                <div className="text-[11px] font-mono">
                  <div className="text-[#66645E]">Computed Canonical SHA-256</div>
                  <div className="mt-1 p-2.5 rounded bg-white border border-[#E5E3DD] break-all text-[#141413]">
                    {result.computed_sha256}
                  </div>
                </div>
              )}

              {result.errors.length > 0 && (
                <div className="space-y-1.5 pt-2 border-t border-[#FECACA]">
                  {result.errors.map((e, i) => (
                    <div key={i} className="text-xs font-mono text-[#991B1B]">
                      • {e}
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <div className="rounded-xl bg-white border border-[#E5E3DD] p-6 space-y-2">
              <h2 className="text-sm font-semibold text-[#141413]">Awaiting Signed Dossier</h2>
              <p className="text-xs text-[#66645E] leading-relaxed">
                Upload or paste any Themis dossier JSON. Use{" "}
                <span className="font-mono text-[#B45309]">Simulate 1-Field Tamper</span> to confirm
                that altering a single score or verdict invalidates both Ed25519 and NIST ML-DSA-65
                immediately.
              </p>
            </div>
          )}

          {serverResult && (
            <div className="rounded-xl bg-white border border-[#E5E3DD] p-4 text-xs font-mono space-y-1">
              <div className="text-[#8C8980] uppercase text-[10px]">
                Backend Cross-Check (/api/v1/verify)
              </div>
              <div className={serverResult.valid ? "text-[#15803D]" : "text-[#DC2626]"}>
                valid={String(serverResult.valid)} · sha256={String(serverResult.sha256_match)} ·
                ed25519={String(serverResult.ed25519_valid)} · ml_dsa_65=
                {String(serverResult.ml_dsa_65_valid)} · key_trusted=
                {String(serverResult.key_trusted)}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function CheckRow({ label, ok }: { label: string; ok: boolean }) {
  return (
    <div className="flex items-center justify-between p-2.5 rounded-lg bg-white border border-[#E5E3DD]">
      <span className="text-[#141413]">{label}</span>
      {ok ? (
        <span className="inline-flex items-center gap-1 text-[#15803D] font-semibold">
          <CheckCircle2 className="h-4 w-4" /> PASS
        </span>
      ) : (
        <span className="inline-flex items-center gap-1 text-[#DC2626] font-semibold">
          <XCircle className="h-4 w-4" /> FAIL
        </span>
      )}
    </div>
  );
}
