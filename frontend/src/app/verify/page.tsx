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
    <div className="space-y-6">
      <div className="space-y-1">
        <div className="flex items-center gap-2 text-xs font-mono text-emerald-300 uppercase tracking-wider">
          <ShieldCheck className="h-3.5 w-3.5" />
          <span>Zero-Trust Client-Side Cryptographic Verifier</span>
        </div>
        <h1 className="text-2xl font-semibold text-slate-50">
          Offline Post-Quantum Dossier Verification
        </h1>
        <p className="text-sm text-slate-400 max-w-3xl">
          Runs <span className="font-mono text-slate-200">SHA-256</span>,{" "}
          <span className="font-mono text-slate-200">Ed25519</span>, and{" "}
          <span className="font-mono text-emerald-300">NIST FIPS 204 ML-DSA-65</span> directly in
          your browser via <span className="font-mono">@noble/post-quantum</span> — zero backend
          trust or network call required.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left: Input & Controls */}
        <div className="lg:col-span-7 rounded-2xl bg-[#111827] border border-slate-800/90 p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <label className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium bg-[#0B0F17] hover:bg-slate-800 text-slate-200 border border-slate-700 cursor-pointer">
              <Upload className="h-3.5 w-3.5 text-sky-400" />
              Upload Dossier `.json`
              <input type="file" accept=".json,application/json" onChange={handleFileUpload} className="hidden" />
            </label>

            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={!rawJson.trim()}
                onClick={handleSimulateTamper}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-amber-500/15 hover:bg-amber-500/25 text-amber-200 border border-amber-500/40 disabled:opacity-40"
              >
                <Zap className="h-3.5 w-3.5" />
                Simulate 1-Field Tamper
              </button>
              {originalJson && (
                <button
                  type="button"
                  onClick={handleRestore}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
                >
                  <RotateCcw className="h-3.5 w-3.5" />
                  Restore Original
                </button>
              )}
            </div>
          </div>

          <textarea
            rows={16}
            value={rawJson}
            onChange={(e) => setRawJson(e.target.value)}
            placeholder='Paste a Themis PQ-signed dossier JSON here (or click "Verify Offline in Browser" from any audited case)...'
            className="w-full rounded-xl bg-[#0B0F17] border border-slate-800 p-3.5 text-xs font-mono text-slate-200 focus:border-sky-500 focus:outline-none"
          />

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              disabled={!rawJson.trim() || verifying}
              onClick={() => runClientVerify(rawJson)}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-500 hover:bg-emerald-400 text-slate-950 disabled:opacity-50"
            >
              <ShieldCheck className="h-4 w-4" />
              Verify Locally in Browser
            </button>
            <button
              type="button"
              disabled={!rawJson.trim()}
              onClick={handleServerCrossCheck}
              className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 disabled:opacity-50"
            >
              <Server className="h-3.5 w-3.5" />
              Cross-Check with Backend
            </button>
          </div>

          {parseError && (
            <div className="rounded-xl bg-rose-500/10 border border-rose-500/30 p-3 text-xs font-mono text-rose-200">
              {parseError}
            </div>
          )}
        </div>

        {/* Right: Verification Scorecard */}
        <div className="lg:col-span-5 space-y-4">
          {result ? (
            <div
              className={`rounded-2xl p-6 border space-y-5 ${
                result.valid
                  ? "bg-emerald-500/10 border-emerald-500/40"
                  : "bg-rose-500/10 border-rose-500/40"
              }`}
            >
              <div className="flex items-center gap-3">
                {result.valid ? (
                  <ShieldCheck className="h-8 w-8 text-emerald-400 shrink-0" />
                ) : (
                  <ShieldX className="h-8 w-8 text-rose-400 shrink-0" />
                )}
                <div>
                  <div className="text-xs font-mono uppercase tracking-wider text-slate-300">
                    Browser Verification Verdict
                  </div>
                  <h2
                    className={`text-xl font-bold font-mono ${
                      result.valid ? "text-emerald-300" : "text-rose-300"
                    }`}
                  >
                    {result.valid ? "PQ-VERIFIED · AUTHENTIC" : "TAMPERED · INVALID SEAL"}
                  </h2>
                </div>
              </div>

              <div className="space-y-2.5 text-xs font-mono">
                <CheckRow label="Canonical JSON SHA-256 Digest" ok={result.sha256_match} />
                <CheckRow label="Classical Ed25519 Signature" ok={result.ed25519_valid} />
                <CheckRow label="Post-Quantum ML-DSA-65 (FIPS 204)" ok={result.ml_dsa_65_valid} />
              </div>

              {result.computed_sha256 && (
                <div className="text-[11px] font-mono">
                  <div className="text-slate-400">Computed Canonical SHA-256</div>
                  <div className="mt-1 p-2 rounded bg-[#0B0F17]/90 border border-slate-800 break-all text-slate-200">
                    {result.computed_sha256}
                  </div>
                </div>
              )}

              {result.errors.length > 0 && (
                <div className="space-y-1.5 pt-2 border-t border-rose-500/30">
                  {result.errors.map((e, i) => (
                    <div key={i} className="text-xs font-mono text-rose-200">
                      • {e}
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <div className="rounded-2xl bg-[#111827] border border-slate-800/90 p-6 space-y-2">
              <h2 className="text-sm font-semibold text-slate-200">Awaiting Signed Dossier</h2>
              <p className="text-xs text-slate-400 leading-relaxed">
                Upload or paste a Themis dossier JSON on the left. Click{" "}
                <span className="text-amber-300 font-mono">Simulate 1-Field Tamper</span> to prove
                that altering a single risk score or verdict invalidates both classical Ed25519 and
                NIST ML-DSA-65 signatures immediately.
              </p>
            </div>
          )}

          {serverResult && (
            <div className="rounded-2xl bg-[#111827] border border-slate-800/90 p-4 text-xs font-mono space-y-1.5">
              <div className="text-slate-400 uppercase">Backend Cross-Check (/api/v1/verify)</div>
              <div className={serverResult.valid ? "text-emerald-300" : "text-rose-300"}>
                valid={String(serverResult.valid)} · sha256={String(serverResult.sha256_match)} ·
                ed25519={String(serverResult.ed25519_valid)} · ml_dsa_65=
                {String(serverResult.ml_dsa_65_valid)}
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
    <div className="flex items-center justify-between p-2.5 rounded-lg bg-[#0B0F17]/80 border border-slate-800">
      <span className="text-slate-200">{label}</span>
      {ok ? (
        <span className="inline-flex items-center gap-1 text-emerald-300 font-semibold">
          <CheckCircle2 className="h-4 w-4" /> PASS
        </span>
      ) : (
        <span className="inline-flex items-center gap-1 text-rose-300 font-semibold">
          <XCircle className="h-4 w-4" /> FAIL
        </span>
      )}
    </div>
  );
}
