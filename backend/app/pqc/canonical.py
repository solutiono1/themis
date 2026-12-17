"""Deterministic canonical JSON serialization and SHA-256 hashing."""

import hashlib
import json
from typing import Any


def canonicalize_payload(payload: dict[str, Any]) -> bytes:
    """Serialize dossier payload deterministically, excluding any signature block."""
    body = {k: v for k, v in payload.items() if k != "signature"}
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
