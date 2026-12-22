import { ed25519 } from "@noble/curves/ed25519.js";
import { ml_dsa65 } from "@noble/post-quantum/ml-dsa.js";
import type { VerifyResponse } from "./types";

/**
 * Fingerprints of the signing keys we trust, fixed when the site is built. They must not come from
 * the dossier itself: anyone can re-sign an edited dossier and embed their own public keys.
 */
const TRUSTED_KEY_IDS = (process.env.NEXT_PUBLIC_THEMIS_TRUSTED_KEY_IDS ?? "")
  .split(",")
  .map((id) => id.trim().toLowerCase())
  .filter(Boolean);

function decodeBase64(b64: string): Uint8Array {
  const binary = atob(b64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i);
  }
  return bytes;
}

function normalizeForJcs(value: unknown): unknown {
  if (Array.isArray(value)) {
    return value.map(normalizeForJcs);
  }
  if (value !== null && typeof value === "object") {
    const obj = value as Record<string, unknown>;
    const sorted: Record<string, unknown> = {};
    for (const key of Object.keys(obj).sort()) {
      const v = obj[key];
      if (v !== undefined) {
        sorted[key] = normalizeForJcs(v);
      }
    }
    return sorted;
  }
  return value;
}

export function canonicalizePayloadBytes(dossier: Record<string, unknown>): Uint8Array {
  const body: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(dossier)) {
    if (k !== "signature") {
      body[k] = v;
    }
  }
  const canonicalJson = JSON.stringify(normalizeForJcs(body));
  return new TextEncoder().encode(canonicalJson);
}

async function sha256Hex(bytes: Uint8Array): Promise<string> {
  const copy = new Uint8Array(bytes.byteLength);
  copy.set(bytes);
  const digest = await crypto.subtle.digest("SHA-256", copy.buffer);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

/**
 * Pure client-side verification of a Themis PQ-signed dossier (zero backend dependency).
 * Checks SHA-256 canonical digest, both signatures, and that the signer is a trusted Themis key.
 */
export async function verifyDossierClientSide(
  dossier: Record<string, unknown>,
  trustedKeyIds: string[] = TRUSTED_KEY_IDS,
): Promise<VerifyResponse> {
  const errors: string[] = [];
  const sig = dossier.signature as Record<string, unknown> | undefined;

  if (!sig || typeof sig !== "object") {
    return {
      valid: false,
      sha256_match: false,
      ed25519_valid: false,
      ml_dsa_65_valid: false,
      key_trusted: false,
      computed_sha256: null,
      errors: ["Missing signature block in dossier JSON."],
    };
  }

  const canonicalBytes = canonicalizePayloadBytes(dossier);
  const computedSha256 = await sha256Hex(canonicalBytes);
  const claimedSha256 = String(sig.payload_sha256 ?? "");
  const sha256Match = computedSha256 === claimedSha256;
  if (!sha256Match) {
    errors.push("Canonical SHA-256 mismatch (payload was altered after sealing).");
  }

  const digestBytes = new TextEncoder().encode(computedSha256);

  let edValid = false;
  try {
    const edSig = decodeBase64(String(sig.ed25519_sig_b64 ?? ""));
    const edPub = decodeBase64(String(sig.ed25519_pub_b64 ?? ""));
    edValid = ed25519.verify(edSig, digestBytes, edPub);
    if (!edValid) {
      errors.push("Ed25519 classical signature failed verification.");
    }
  } catch (err) {
    errors.push(`Ed25519 decode/verify error: ${err instanceof Error ? err.message : String(err)}`);
  }

  let mldsaValid = false;
  try {
    const pqSig = decodeBase64(String(sig.ml_dsa_65_sig_b64 ?? ""));
    const pqPub = decodeBase64(String(sig.ml_dsa_65_pub_b64 ?? ""));
    mldsaValid = ml_dsa65.verify(pqSig, digestBytes, pqPub);
    if (!mldsaValid) {
      errors.push("NIST ML-DSA-65 post-quantum signature failed verification.");
    }
  } catch (err) {
    errors.push(`ML-DSA-65 decode/verify error: ${err instanceof Error ? err.message : String(err)}`);
  }

  let keyId: string | null = null;
  try {
    const edPub = decodeBase64(String(sig.ed25519_pub_b64 ?? ""));
    const pqPub = decodeBase64(String(sig.ml_dsa_65_pub_b64 ?? ""));
    const joined = new Uint8Array(edPub.length + pqPub.length);
    joined.set(edPub);
    joined.set(pqPub, edPub.length);
    keyId = await sha256Hex(joined);
  } catch {
    // Undecodable keys are already reported above.
  }
  const keyTrusted = keyId !== null && trustedKeyIds.includes(keyId);
  if (!keyTrusted) {
    errors.push(
      trustedKeyIds.length === 0
        ? "This site has no trusted signing keys configured, so the signer cannot be confirmed."
        : "Signed by an unknown key (not a trusted Themis signing key).",
    );
  }

  return {
    valid: sha256Match && edValid && mldsaValid && keyTrusted,
    key_trusted: keyTrusted,
    key_id: keyId,
    sha256_match: sha256Match,
    ed25519_valid: edValid,
    ml_dsa_65_valid: mldsaValid,
    computed_sha256: computedSha256,
    errors,
  };
}
