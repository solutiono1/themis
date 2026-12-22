"""Local checks that need no subnet and run on every audit."""

from __future__ import annotations

import re
from typing import Any

# These are simple screening lists. They do not replace a check against official sanctions lists.
EMBARGOED_COUNTRIES = {
    "IR": "Iran",
    "IRN": "Iran",
    "IRAN": "Iran",
    "ISLAMIC REPUBLIC OF IRAN": "Iran",
    "KP": "North Korea",
    "PRK": "North Korea",
    "NORTH KOREA": "North Korea",
    "CU": "Cuba",
    "CUB": "Cuba",
    "CUBA": "Cuba",
}
EMBARGOED_PORTS = {
    "bandar abbas": "Iran",
    "bushehr": "Iran",
    "chabahar": "Iran",
    "nampo": "North Korea",
    "chongjin": "North Korea",
    "havana": "Cuba",
    "mariel": "Cuba",
}
HIGH_RISK_CORRIDORS = ("red sea", "aden", "suez", "black sea", "odessa", "odesa")

# HS prefixes without dots, so "8507.60", "850760" and "8507600000" all match
CONTROLLED_HS_PREFIXES: dict[str, str] = {
    "850760": "Hazardous lithium-ion battery classification requires UN3480/IMDG verification",
    "8486": "Semiconductor manufacturing equipment subject to dual-use export controls",
    "8542": "Integrated circuits / compute accelerators require end-user license screening",
    "2844": "Radioactive / fissile material HS chapter triggers mandatory customs hold",
    "8401": "Nuclear reactor equipment requires export control verification",
    "8806": "Unmanned aircraft / drone components require export control verification",
    "93": "Controlled defense / munitions chapter",
}
SUSPICIOUS_TLDS = (".xyz", ".top", ".tk", ".click", ".buzz", ".gq", ".ml")
FREE_EMAIL_DOMAINS = ("gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "proton.me")

_NUCLEAR_GOODS = re.compile(r"\b(uranium|plutonium|fissile)\b", re.IGNORECASE)
_LITHIUM_BATTERY = re.compile(
    r"(?=.*\b(lithium|li-ion)\b)(?=.*(batter|cell|rack|pack))", re.IGNORECASE | re.DOTALL
)
# Machinery, electronics, vehicles, aircraft and instruments can legitimately contain batteries
_BATTERY_HS_CHAPTERS = ("84", "85", "87", "88", "90")


def normalize_hs(code: str) -> str:
    """Keep only the digits of an HS code."""
    return re.sub(r"\D", "", code)


def normalize_domain(value: str) -> str:
    """Reduce a URL, email address or hostname to a plain lowercase domain."""
    host = re.sub(r"^[a-z][a-z0-9+.-]*://", "", value.strip().lower())
    return re.split(r"[/?#:]", host)[0].rsplit("@", 1)[-1].removeprefix("www.").strip(".")


def controlled_hs_reason(code: str) -> str | None:
    """Explain why an HS code is controlled, or return None."""
    digits = normalize_hs(code)
    return next((why for p, why in CONTROLLED_HS_PREFIXES.items() if digits.startswith(p)), None)


def embargoed_country(country: str, *ports: str) -> str | None:
    """Return the embargoed country named by a country code, country name or port."""
    if match := EMBARGOED_COUNTRIES.get(country.strip().upper()):
        return match
    places = " ".join(ports).lower()
    for name, result in [*EMBARGOED_PORTS.items(), ("iran", "Iran"), ("north korea", "North Korea")]:
        if re.search(rf"\b{name}\b", places):
            return result
    return None


def corridor_is_high_risk(*places: str) -> bool:
    """True if any place is on a route with active maritime disruption."""
    text = " ".join(places).lower()
    return any(re.search(rf"\b{name}\b", text) for name in HIGH_RISK_CORRIDORS)


def is_misdeclared_battery(description: str, hs_code: str) -> bool:
    """True for lithium batteries declared under an HS chapter that cannot contain them."""
    digits = normalize_hs(hs_code)
    return bool(
        digits
        and _LITHIUM_BATTERY.search(description)
        and not digits.startswith(_BATTERY_HS_CHAPTERS)
    )


def names_nuclear_goods(text: str) -> bool:
    """True if the text names nuclear material."""
    return bool(_NUCLEAR_GOODS.search(text))


def _mismatch_risk(expected: float, declared: float) -> float:
    """Totals that are off by a factor of two or more are treated as severe."""
    low, high = sorted((abs(expected), abs(declared)))
    return 0.95 if high >= low * 2 else 0.78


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
            risk = max(risk, _mismatch_risk(expected, declared))

        hs_code = str(item.get("hs_code") or "")
        if is_misdeclared_battery(item["description"], hs_code):
            flags.append(
                f"HS Code misclassification: Lithium batteries declared under {hs_code}"
            )
            risk = max(risk, 0.92)

    header_total = float(
        context.get("declared_value_usd") or context.get("claimed_amount_usd") or 0.0
    )
    if items and abs(computed_sum - header_total) > 5.0:
        flags.append(
            f"Header total ${header_total:,.2f} disagrees with computed line-item sum ${computed_sum:,.2f}"
        )
        risk = max(risk, _mismatch_risk(computed_sum, header_total))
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


def _check_shipment(context: dict[str, Any]) -> tuple[float, list[str]]:
    """Screen the route, supplier and goods of a shipment."""
    risk = 0.0
    flags: list[str] = []
    ports = (str(context["origin_port"]), str(context["destination_port"]))

    if country := embargoed_country(str(context["origin_country"]), *ports):
        flags.append(f"Route involves {country}, which is under comprehensive sanctions")
        risk = max(risk, 0.95)
    if corridor_is_high_risk(*ports):
        flags.append("Transit corridor intersects active maritime disruption / war-risk zone")
        risk = max(risk, 0.40)

    domain = normalize_domain(str(context.get("supplier_domain") or ""))
    if not domain:
        flags.append("No verifiable corporate supplier domain provided")
    elif domain.endswith(SUSPICIOUS_TLDS):
        flags.append(f"High-risk throwaway TLD on supplier domain ({domain})")
        risk = max(risk, 0.60)
    elif domain in FREE_EMAIL_DOMAINS:
        flags.append(f"Consumer webmail domain ({domain}) on commercial freight filing")
        risk = max(risk, 0.60)

    items = context.get("line_items", [])
    for item in items:
        hs_code = str(item.get("hs_code") or "")
        if reason := controlled_hs_reason(hs_code):
            flags.append(f"HS {hs_code}: {reason}")
            risk = max(risk, 0.60)
    goods = " ".join([str(context.get("invoice_text") or ""), *(i["description"] for i in items)])
    if names_nuclear_goods(goods):
        flags.append("Goods description names nuclear material")
        risk = max(risk, 0.95)
    return risk, flags


def run_local_checks(context: dict[str, Any]) -> dict[str, Any]:
    """Run every local check and return the highest risk with all flags."""
    outcomes = [_check_line_items(context), _check_payment_wording(context)]
    if context["workflow"] == "shipment_audit":
        outcomes.append(_check_shipment(context))
    return {
        "risk_signal": max(risk for risk, _ in outcomes),
        "flags": [flag for _, flags in outcomes for flag in flags],
        "line_items_checked": len(context.get("line_items", [])),
    }
