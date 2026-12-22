"""Batch CSV vessel manifest screening for enterprise pre-shipment compliance."""

from __future__ import annotations

import csv
import io
import re
from typing import Any

from app.engine.rules import (
    FREE_EMAIL_DOMAINS,
    SUSPICIOUS_TLDS,
    controlled_hs_reason,
    corridor_is_high_risk,
    embargoed_country,
    is_misdeclared_battery,
    names_nuclear_goods,
    normalize_domain,
)

MAX_BATCH_ROWS = 100

_KNOWN_COLUMNS = {
    "case_ref",
    "container_id",
    "supplier_name",
    "supplier",
    "supplier_domain",
    "domain",
    "hs_code",
    "declared_value_usd",
    "value_usd",
    "value",
}
_USD_AMOUNT = re.compile(r"(?:US)?\$?\s*(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?")


def _parse_usd(raw: str) -> float | None:
    """Parse a plain USD amount. Returns None for anything ambiguous or in another currency."""
    text = re.sub(r"^USD\s*|\s*USD$", "", raw.strip(), flags=re.IGNORECASE)
    match = _USD_AMOUNT.fullmatch(text)
    if not match:
        return None
    return float(match.group(1).replace(",", "") + (match.group(2) or ""))


def screen_manifest_csv(csv_text: str) -> dict[str, Any]:
    """Parse and risk-screen up to 100 vessel manifest shipment rows from CSV."""
    stripped = csv_text.strip()
    if not stripped:
        raise ValueError("CSV manifest payload is empty.")

    reader = csv.DictReader(io.StringIO(stripped))
    if not reader.fieldnames:
        raise ValueError("CSV manifest is missing a header row.")
    if not _KNOWN_COLUMNS & {name.strip().lower() for name in reader.fieldnames}:
        raise ValueError("CSV header has no recognised columns. Use commas to separate columns.")

    raw_rows = list(reader)
    if len(raw_rows) > MAX_BATCH_ROWS:
        raise ValueError(
            f"CSV manifest has {len(raw_rows)} rows; the limit is {MAX_BATCH_ROWS}. "
            "Split the file so that every container is screened."
        )

    rows_out: list[dict[str, Any]] = []
    total_exposure = 0.0
    flagged_exposure = 0.0

    for idx, raw_row in enumerate(raw_rows, start=1):
        # DictReader files extra cells under None and fills missing cells with None
        malformed = None in raw_row or None in raw_row.values()
        norm = {
            k.strip().lower(): (v or "").strip() for k, v in raw_row.items() if k is not None
        }

        case_ref = norm.get("case_ref") or norm.get("container_id") or f"ROW-{idx:03d}"
        supplier_name = norm.get("supplier_name") or norm.get("supplier") or "Unknown Supplier"
        supplier_domain = norm.get("supplier_domain") or norm.get("domain") or ""
        origin_country = (norm.get("origin_country") or norm.get("country") or "UNKNOWN").upper()
        origin_port = norm.get("origin_port") or "Unknown Origin"
        destination_port = norm.get("destination_port") or "Unknown Destination"
        hs_code = norm.get("hs_code") or ""
        description = norm.get("description") or norm.get("goods") or "Commercial cargo"
        raw_value = (
            norm.get("declared_value_usd") or norm.get("value_usd") or norm.get("value") or ""
        )
        parsed_value = _parse_usd(raw_value)
        declared_value = parsed_value or 0.0

        risk = 8
        flags: list[str] = []

        # 0. Rows we cannot read reliably always go to a person
        if malformed:
            risk += 40
            flags.append("Row has a different number of columns than the header; values may be shifted")
        if parsed_value is None:
            risk += 40
            flags.append(f"Declared value '{raw_value[:40]}' is missing or not a plain USD amount")

        # 1. Controlled / hazardous HS code screening
        if reason := controlled_hs_reason(hs_code):
            risk += 38
            flags.append(f"HS {hs_code}: {reason}")
        if is_misdeclared_battery(description, hs_code):
            risk += 70
            flags.append(f"HS Code misclassification: Lithium batteries declared under {hs_code}")
        if names_nuclear_goods(description):
            risk += 70
            flags.append("Goods description names nuclear material")
        if not hs_code:
            risk += 18
            flags.append("Missing HS tariff code on commercial manifest row")

        # 2. Shell supplier & domain anomaly screening
        dom_lower = normalize_domain(supplier_domain)
        name_lower = supplier_name.lower()
        if not dom_lower:
            risk += 20
            flags.append("No verifiable corporate supplier domain provided")
        elif dom_lower.endswith(SUSPICIOUS_TLDS):
            risk += 42
            flags.append(f"High-risk throwaway TLD detected on supplier domain ({supplier_domain})")
        elif dom_lower in FREE_EMAIL_DOMAINS:
            risk += 30
            flags.append(f"Consumer webmail domain ({supplier_domain}) on commercial freight filing")

        if any(tok in name_lower for tok in ("shell", "offshore", "quick-export", "fast-trading")):
            risk += 28
            flags.append("Supplier naming pattern matches high-risk shell-entity heuristics")

        # 3. Value anomaly checks
        if declared_value >= 250000:
            risk += 16
            flags.append(f"High-value container (${declared_value:,.0f} USD) requires enhanced customs review")
        elif 0 < declared_value < 500 and any(
            kw in description.lower() for kw in ("sensor", "gpu", "battery", "inverter", "optics")
        ):
            risk += 34
            flags.append("Severe under-valuation anomaly relative to declared industrial electronics")

        # 4. Corridor / transshipment risk
        if country := embargoed_country(origin_country, origin_port, destination_port):
            risk += 80
            flags.append(f"Route involves {country}, which is under comprehensive sanctions")
        if corridor_is_high_risk(origin_port, destination_port, description):
            risk += 22
            flags.append("Transit corridor intersects active maritime disruption / war-risk zone")

        risk_score = min(100, risk)
        if risk_score >= 70:
            verdict = "REJECT"
        elif risk_score >= 35:
            verdict = "HOLD_FOR_REVIEW"
        else:
            verdict = "APPROVE"

        total_exposure += declared_value
        if verdict != "APPROVE":
            flagged_exposure += declared_value

        rows_out.append(
            {
                "row_number": idx,
                "case_ref": case_ref,
                "supplier_name": supplier_name,
                "supplier_domain": supplier_domain,
                "origin_country": origin_country,
                "origin_port": origin_port,
                "destination_port": destination_port,
                "hs_code": hs_code,
                "description": description,
                "declared_value_usd": declared_value,
                "risk_score": risk_score,
                "verdict": verdict,
                "flags": flags,
            }
        )

    if not rows_out:
        raise ValueError("CSV manifest contained no shipment rows.")

    rows_out.sort(key=lambda r: r["risk_score"], reverse=True)

    return {
        "total_rows": len(rows_out),
        "reject_count": sum(1 for r in rows_out if r["verdict"] == "REJECT"),
        "hold_count": sum(1 for r in rows_out if r["verdict"] == "HOLD_FOR_REVIEW"),
        "approve_count": sum(1 for r in rows_out if r["verdict"] == "APPROVE"),
        "total_exposure_usd": round(total_exposure, 2),
        "flagged_exposure_usd": round(flagged_exposure, 2),
        "rows": rows_out,
    }
