"""Web and social results only count when they are about the case."""

import asyncio
import json
from datetime import date, timedelta

import httpx
import pytest

from app.config import settings
from app.subnets import adapters
from app.subnets.osint import adverse_mentions, core_name, place_name

SHIPMENT = {
    "workflow": "shipment_audit", "supplier_name": "Acme Optics Co., Ltd.",
    "supplier_domain": "acme.com", "origin_country": "DE", "origin_port": "Hamburg",
    "destination_port": "Newark", "shipment_date": "2026-12-15",
}
CLAIM = {
    "workflow": "claim_audit", "vendor_name": "QuickFix Marine",
    "incident_location": "Port of Long Beach, CA", "incident_date": "2026-01-05",
    "claimed_cause": "Severe hailstorm and flash flood",
}


@pytest.fixture
def upstream(monkeypatch):
    """Fake both search services and record what was asked."""
    monkeypatch.setattr(settings, "desearch_api_key", "k")
    monkeypatch.setattr(settings, "macrocosmos_api_key", "k")
    state = {"texts": [], "requests": []}

    def handler(request: httpx.Request) -> httpx.Response:
        state["requests"].append(request)
        rows = [{"snippet": t, "text": t, "link": "https://news.example/1"} for t in state["texts"]]
        return httpx.Response(200, json={"data": rows})

    real_client = httpx.AsyncClient

    def client(**kw):
        kw.pop("http2", None)
        return real_client(transport=httpx.MockTransport(handler), **kw)

    monkeypatch.setattr(adapters.httpx, "AsyncClient", client)
    return state


def _run(adapter, context):
    return asyncio.run(adapter().run(context))


BOTH = pytest.mark.parametrize("adapter", [adapters.DesearchAdapter, adapters.DataUniverseAdapter])


@BOTH
@pytest.mark.parametrize(
    "text",
    [
        "Acme Optics wins award for fraud prevention",
        "Acme Optics joins the fight against counterfeit goods",
        "Hamburg police seize fake handbags",
        "Acme Opticsworld is a scam",
    ],
)
def test_innocent_results_raise_nothing(upstream, adapter, text) -> None:
    upstream["texts"] = [text]
    result = _run(adapter, SHIPMENT)
    assert result.mode == "live"
    assert result.flags == [] and result.risk_signal <= 0.1


@BOTH
def test_real_adverse_mention_is_a_lead_not_a_verdict(upstream, adapter) -> None:
    upstream["texts"] = ["Buyers say Acme Optics is a scam"]
    result = _run(adapter, SHIPMENT)
    assert result.risk_signal == 0.6
    assert "check the source" in result.flags[0]


def test_search_terms_do_not_ask_for_fraud(upstream) -> None:
    _run(adapters.DesearchAdapter, SHIPMENT)
    query = upstream["requests"][0].url.params["query"].lower()
    assert '"acme optics"' in query and "fraud" not in query and "scam" not in query


@pytest.mark.parametrize(
    ("text", "confirmed"),
    [("Hail pounds Long Beach terminals", True), ("Hail in Denver", False), ("Long Beach fair", False)],
)
def test_incident_needs_place_and_event(upstream, text, confirmed) -> None:
    upstream["texts"] = [text]
    result = _run(adapters.DesearchAdapter, CLAIM)
    assert (result.flags == []) is confirmed


def test_social_search_uses_the_incident_date(upstream) -> None:
    _run(adapters.DataUniverseAdapter, CLAIM)
    body = json.loads(upstream["requests"][0].content)
    assert (body["start_date"], body["end_date"]) == ("2026-01-03", "2026-01-09")
    assert body["keywords"] == ["Long Beach", "hail"] and body["keyword_mode"] == "all"


@pytest.mark.parametrize("bad", ["last week", (date.today() + timedelta(days=9)).isoformat()])
def test_unusable_incident_date_means_not_run(upstream, bad) -> None:
    result = _run(adapters.DataUniverseAdapter, {**CLAIM, "incident_date": bad})
    assert (result.mode, result.status) == ("fallback", "degraded")
    assert upstream["requests"] == []


def test_name_helpers() -> None:
    assert core_name("Shenzhen Nova Optics Co., Ltd.") == "Shenzhen Nova Optics"
    assert place_name("Port of Long Beach, CA") == "Long Beach"
    assert adverse_mentions("", ["scam"]) == []
