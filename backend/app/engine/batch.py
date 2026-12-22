"""Batch CSV vessel manifest screening for enterprise pre-shipment compliance."""

from __future__ import annotations

import csv
import io
from typing import Any

MAX_BATCH_ROWS = 100

_CONTROLLED_HS_PREFIXES: dict[str, str] = {
    "8507.60": "Hazardous lithium-ion battery classification requires UN3480/IMDG verification",
    "8486": "Semiconductor manufacturing equipment subject to dual-use export controls",
    "8542": "Integrated circuits / compute accelerators require end-user license screening",
    "2844": "Radioactive / fissile material HS chapter triggers mandatory customs hold",
    "8806": "Unmanned aircraft / drone components require export control verification",
    "9301": "Controlled defense / munitions chapter",
}

_SUSPICIOUS_TLDS = (".xyz", ".top", ".tk", ".click", ".buzz", ".gq", ".ml")
_FREE_EMAIL_DOMAINS = ("gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "proton.me")
_HIGH_RISK_CORRIDORS = ("red sea", "aden", "suez", "black sea", "odessa", "bandar abbas")


def _parse_float(raw: str | None) -> float:
    if not raw:
        return 0.0
    cleaned = raw.replace("$", "").replace(",", "").strip()
    try:
        return max(0.0, float(cleaned))
    except ValueError:
        return 0.0


def screen_manifest_csv(csv_text: str) -> dict[str, Any]:
    """Parse and risk-screen up to 100 vessel manifest shipment rows from CSV."""
    stripped = csv_text.strip()
    if not stripped:
        raise ValueError("CSV manifest payload is empty.")

    reader = csv.DictReader(io.StringIO(stripped))
    if not reader.fieldnames:
        raise ValueError("CSV manifest is missing a header row.")

    rows_out: list[dict[str, Any]] = []
    total_exposure = 0.0
    flagged_exposure = 0.0

    for idx, raw_row in enumerate(reader, start=1):
        if idx > MAX_BATCH_ROWS:
            break
        norm = {(k or "").strip().lower(): (v or "").strip() for k, v in raw_row.items()}

        case_ref = norm.get("case_ref") or norm.get("container_id") or f"ROW-{idx:03d}"
        supplier_name = norm.get("supplier_name") or norm.get("supplier") or "Unknown Supplier"
        supplier_domain = norm.get("supplier_domain") or norm.get("domain") or ""
        origin_country = (norm.get("origin_country") or norm.get("country") or "CN").upper()
        origin_port = norm.get("origin_port") or "Unknown Origin"
        destination_port = norm.get("destination_port") or "Unknown Destination"
        hs_code = norm.get("hs_code") or ""
        description = norm.get("description") or norm.get("goods") or "Commercial cargo"
        declared_value = _parse_float(
            norm.get("declared_value_usd") or norm.get("value_usd") or norm.get("value")
        )

        risk = 8
        flags: list[str] = []

        # 1. Controlled / hazardous HS code screening
        for prefix, reason in _CONTROLLED_HS_PREFIXES.items():
            if hs_code.startswith(prefix):
                risk += 38
                flags.append(f"HS {hs_code}: {reason}")
                break
        if not hs_code:
            risk += 18
            flags.append("Missing HS tariff code on commercial manifest row")

        # 2. Shell supplier & domain anomaly screening
        dom_lower = supplier_domain.lower()
        name_lower = supplier_name.lower()
        if not dom_lower:
            risk += 20
            flags.append("No verifiable corporate supplier domain provided")
        elif any(dom_lower.endswith(tld) for tld in _SUSPICIOUS_TLDS):
            risk += 42
            flags.append(f"High-risk throwaway TLD detected on supplier domain ({supplier_domain})")
        elif dom_lower in _FREE_EMAIL_DOMAINS:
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
        corridor_text = f"{origin_port} {destination_port} {description}".lower()
        if any(c in corridor_text for c in _HIGH_RISK_CORRIDORS):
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
