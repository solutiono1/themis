/**
 * Canonical JSON (RFC 8785). Must produce the same bytes as backend/app/pqc/canonical.py.
 *
 * Built as a string because JavaScript objects always list integer-like keys first.
 */
export function canonicalJson(value: unknown): string {
  if (Array.isArray(value)) {
    return `[${value.map(canonicalJson).join(",")}]`;
  }
  if (value !== null && typeof value === "object") {
    const obj = value as Record<string, unknown>;
    const members = Object.keys(obj)
      .filter((key) => obj[key] !== undefined)
      .sort()
      .map((key) => `${canonicalJson(key)}:${canonicalJson(obj[key])}`);
    return `{${members.join(",")}}`;
  }
  if (typeof value === "number" && !Number.isFinite(value)) {
    throw new Error("Dossier contains a number that JSON cannot represent.");
  }
  if (typeof value === "string" && /\p{Surrogate}/u.test(value)) {
    throw new Error("Dossier contains invalid Unicode text.");
  }
  return JSON.stringify(value);
}
