"""Local checks that need no subnet and run on every audit."""

from __future__ import annotations

from typing import Any


def _check_line_items(context: dict[str, Any]) -> tuple[float, list[str]]:
    """Check line-item arithmetic, HS codes and the header total."""
    items = context.get("line_items", [])
    risk = 0.0
    flags: list[str] = []
    computed_sum = 0.0

    for item in items:
        expected = round(float(item["quantity"]) * float(item["unit_price_usd"]), 2)
        declared = round(float(item["declared_total_usd"]), 2)
        computed_sum += expected
        if abs(expected - declared) > 1.0:
            flags.append(
                f"Line item '{item['description']}' math mismatch: "
                f"{item['quantity']} x ${item['unit_price_usd']:.2f} = ${expected:,.2f}, "
                f"but declared ${declared:,.2f}"
            )
            risk = max(risk, 0.78)

        if "lithium" in item["description"].lower() and str(item.get("hs_code", "")).startswith(
            "3926"
        ):
            flags.append(
                "HS Code misclassification: Lithium-ion batteries declared under 3926.90 (Plastic Articles)"
            )
            risk = max(risk, 0.92)

    header_total = float(
        context.get("declared_value_usd") or context.get("claimed_amount_usd") or 0.0
    )
    if items and abs(computed_sum - header_total) > 5.0:
        flags.append(
            f"Header total ${header_total:,.2f} disagrees with computed line-item sum ${computed_sum:,.2f}"
        )
        risk = max(risk, 0.80)
    return risk, flags


def _check_payment_wording(context: dict[str, Any]) -> tuple[float, list[str]]:
    """Look for the wording used in payment-diversion fraud."""
    text = " ".join(
        str(context.get(key) or "")
        for key in ("invoice_text", "repair_invoice_text", "claim_narrative")
    ).lower()
    if "urgent wire change" in text or "offshore account" in text:
        return 0.88, ["Document asks for a sudden wire change or an offshore account"]
    return 0.0, []


def run_local_checks(context: dict[str, Any]) -> dict[str, Any]:
    """Run every local check and return the highest risk with all flags."""
    outcomes = [_check_line_items(context), _check_payment_wording(context)]
    return {
        "risk_signal": max(risk for risk, _ in outcomes),
        "flags": [flag for _, flags in outcomes for flag in flags],
        "line_items_checked": len(context.get("line_items", [])),
    }
