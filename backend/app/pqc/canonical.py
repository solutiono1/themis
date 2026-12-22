"""Canonical JSON (RFC 8785) and SHA-256 hashing.

The browser verifier in frontend/src/lib/canonicalJson.ts must produce the same bytes.
"""

import hashlib
import json
import math
from typing import Any

_MAX_SAFE_INTEGER = 2**53 - 1


def _format_number(value: int | float) -> str:
    """Write a number the way JavaScript's JSON.stringify does."""
    if isinstance(value, int):
        if abs(value) <= _MAX_SAFE_INTEGER:
            return str(value)
        try:
            value = float(value)  # JavaScript reads every number as a double
        except OverflowError as exc:
            raise ValueError("Number is too large for canonical JSON") from exc
    if not math.isfinite(value):
        raise ValueError("NaN and infinity are not allowed in canonical JSON")
    if value == 0:
        return "0"

    # repr() gives the same shortest digits as JavaScript. Only the layout differs.
    sign = "-" if value < 0 else ""
    mantissa, _, exponent = repr(abs(value)).partition("e")
    whole, _, fraction = mantissa.partition(".")
    fraction = "" if fraction == "0" else fraction
    digits = (whole + fraction).lstrip("0")
    point = len(whole) + int(exponent or 0) - (len(whole + fraction) - len(digits))
    digits = digits.rstrip("0")

    if len(digits) <= point <= 21:
        return sign + digits + "0" * (point - len(digits))
    if 0 < point <= 21:
        return f"{sign}{digits[:point]}.{digits[point:]}"
    if -6 < point <= 0:
        return f"{sign}0.{'0' * -point}{digits}"
    tail = f".{digits[1:]}" if len(digits) > 1 else ""
    return f"{sign}{digits[0]}{tail}e{point - 1:+d}"


def _serialize(value: Any) -> str:
    if value is None or isinstance(value, (bool, str)):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, (int, float)):
        return _format_number(value)
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(_serialize(item) for item in value) + "]"
    if isinstance(value, dict):
        # RFC 8785 sorts keys by UTF-16 code units, as JavaScript does
        keys = sorted(value, key=lambda k: k.encode("utf-16-be", "surrogatepass"))
        return "{" + ",".join(f"{_serialize(k)}:{_serialize(value[k])}" for k in keys) + "}"
    raise TypeError(f"{type(value).__name__} is not a JSON value")


def canonicalize_payload(payload: dict[str, Any]) -> bytes:
    """Serialize a dossier deterministically, leaving out its signature block.

    Raises ValueError for values that JSON cannot represent.
    """
    body = {k: v for k, v in payload.items() if k != "signature"}
    return _serialize(body).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    """Compute lowercase hexadecimal SHA-256 digest."""
    return hashlib.sha256(data).hexdigest()
