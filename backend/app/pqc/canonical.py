"""Deterministic canonical JSON serialization (RFC 8785 number-normalized) and SHA-256 hashing."""

import hashlib
import json
from typing import Any


def _normalize_for_jcs(value: Any) -> Any:
    """Normalize whole-number floats to ints so Python and JS JSON.parse/stringify match byte-for-byte."""
    if isinstance(value, bool):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, dict):
        return {k: _normalize_for_jcs(v) for k, v in sorted(value.items())}
    if isinstance(value, list):
        return [_normalize_for_jcs(item) for item in value]
    return value


def canonicalize_payload(payload: dict[str, Any]) -> bytes:
    """Serialize dossier payload deterministically, excluding any signature block."""
    body = _normalize_for_jcs({k: v for k, v in payload.items() if k != "signature"})
    serialized = json.dumps(
        body,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return serialized.encode("utf-8")


def sha256_hex(data: bytes) -> str:
    """Compute lowercase hexadecimal SHA-256 digest."""
    return hashlib.sha256(data).hexdigest()
