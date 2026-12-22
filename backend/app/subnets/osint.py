"""Decide whether open-web text is really about the case being audited."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone

_COMPANY_SUFFIX = re.compile(
    r"[\s,]+(?:co|company|corp|corporation|inc|incorporated|llc|ltd|limited|plc|gmbh|ag|ab|as|bv|"
    r"nv|sa|srl|spa|fze|fzco|pte|pty|kk|oy)\.?$",
    re.IGNORECASE,
)
_ADVERSE = re.compile(
    r"\b(scam\w*|fraud\w*|counterfeit\w*|sanctioned|sanctions violations?|fake)\b", re.IGNORECASE
)
# Wording where "fraud" describes good news or a service
_BENIGN = re.compile(
    r"\b(?:anti|counter)[- ]?(?:fraud|scam|counterfeit\w*)\b"
    r"|\b(?:fraud|scam|counterfeit\w*)[- ](?:prevention|protection|detection|awareness|free)\b"
    r"|\b(?:prevent|detect|fight|combat|stop|against)(?:s|ing)?\s+(?:\w+\s+)?"
    r"(?:fraud|scams?|counterfeit\w*)\b",
    re.IGNORECASE,
)
_INCIDENT_WORDS = (
    "hail", "flood", "storm", "hurricane", "typhoon", "cyclone", "tornado", "lightning", "snow",
    "earthquake", "tsunami", "fire", "explosion",
)
_PLACE_NOISE = {"port", "terminal", "harbor", "harbour", "yard", "city", "north", "south", "east", "west"}


def core_name(name: str) -> str:
    """Remove trailing legal suffixes such as 'Co., Ltd.' from a company name."""
    current = name.strip()
    while (shorter := _COMPANY_SUFFIX.sub("", current).strip(" ,.")) != current:
        current = shorter
    return current


def _mentions(phrase: str, text: str) -> bool:
    words = re.findall(r"\w+", phrase)
    return bool(words) and bool(
        re.search(r"\b" + r"\W+".join(map(re.escape, words)) + r"\b", text, re.IGNORECASE)
    )


def adverse_mentions(entity: str, texts: list[str]) -> list[str]:
    """Return the texts that name the entity next to an adverse term."""
    name = core_name(entity)
    if len(name) < 3:
        return []
    return [t for t in texts if _mentions(name, t) and _ADVERSE.search(_BENIGN.sub(" ", t))]


def incident_words(cause: str) -> list[str]:
    """Return the publicly observable events named in a claimed cause."""
    return [word for word in _INCIDENT_WORDS if re.search(rf"\b{word}", cause, re.IGNORECASE)]


def place_name(location: str) -> str:
    """Turn 'Port of Long Beach, CA' into 'Long Beach'."""
    return re.sub(r"^(?:port|city)\s+of\s+", "", location.split(",")[0].strip(), flags=re.IGNORECASE)


def incident_is_corroborated(cause: str, location: str, texts: list[str]) -> bool:
    """True if any text mentions both the place and the claimed event."""
    words = incident_words(cause)
    place = [w for w in re.findall(r"\w+", place_name(location)) if w.lower() not in _PLACE_NOISE]
    return any(
        _mentions(" ".join(place), text)
        and any(re.search(rf"\b{word}", text, re.IGNORECASE) for word in words)
        for text in texts
    )


def incident_window(incident_date: str) -> tuple[date, date]:
    """Return the search window around an incident. Raises ValueError for unusable dates."""
    day = date.fromisoformat(incident_date.strip()[:10])
    today = datetime.now(timezone.utc).date()
    if day > today:
        raise ValueError("The incident date is in the future")
    return day - timedelta(days=2), min(day + timedelta(days=4), today)
