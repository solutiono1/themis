"""Keep personal and bank details out of the plaintext dossier. They belong in the vault."""

from __future__ import annotations

import re
from typing import Any

_MASK = "[redacted]"
# Written by Themis, never by the caller. A hash made only of digits is not an account number.
_SYSTEM_FIELDS = {"sha256", "dhash", "matched_case_id"}
_BANK_DETAILS = re.compile(
    r"\b[A-Z]{2}\d{2}(?:[ -]?[A-Z0-9]{4}){3,7}(?:[ -]?[A-Z0-9]{1,3})?\b"  # IBAN
    r"|\b\d{4}([ -])\d{4}\1\d{4}\1\d{1,7}\b"  # card number in groups of four
    r"|(?<!THM-\d{8}-)\b\d{12,19}\b"  # card or long account number without spaces
)


def build_redactor(private_values: list[str]) -> Any:
    """Return a function that masks the given values and bank details in any JSON value."""
    values = sorted({v.strip() for v in private_values if v and v.strip()}, key=len, reverse=True)
    known = (
        re.compile(
            "|".join(rf"(?<![^\W_]){re.escape(v)}(?![^\W_])" for v in values), re.IGNORECASE
        )
        if values
        else None
    )

    def redact(value: Any) -> Any:
        if isinstance(value, str):
            if known:
                value = known.sub(_MASK, value)
            return _BANK_DETAILS.sub(_MASK, value)
        if isinstance(value, list):
            return [redact(item) for item in value]
        if isinstance(value, dict):
            return {
                key: item if key in _SYSTEM_FIELDS else redact(item)
                for key, item in value.items()
            }
        return value

    return redact
