"""Metered endpoints must only release a dossier for a payment that really settled."""

import base64
import json

import httpx
import pytest

from app.config import settings
from app.payments import x402

URL = "/api/v1/metered/audit/shipment"
WS = {"X-Themis-Workspace": "ws_payments_test_workspace"}
PAY_TO = "0x209693Bc6afc0C5328bA36FaF03C514EF312287C"
SHIPMENT = {
    "supplier_name": "Nordic Maritime Components AB",
    "origin_country": "SE",
    "origin_port": "Gothenburg",
    "destination_port": "Antwerp",
    "shipment_date": "2026-12-19",
    "declared_value_usd": 18000.0,
}


def _header(payload: dict) -> dict[str, str]:
    return {**WS, "X-PAYMENT": base64.b64encode(json.dumps(payload).encode()).decode()}


def _x402(nonce: str = "0x" + "ab" * 32, **auth) -> dict:
    return {
        "x402Version": 1,
        "scheme": "exact",
        "network": "base",
        "payload": {
            "signature": "0x00",
            "authorization": {
                "from": "0x857b06519E91e3A54538791bDbb0E22373e36b66",
                "to": PAY_TO,
                "value": "1500000",
                "validAfter": "0",
                "validBefore": "9999999999",
                "nonce": nonce,
                **auth,
            },
        },
    }


@pytest.fixture
def facilitator(monkeypatch):
    """Turn on x402 mode against a fake facilitator whose replies tests can change."""
    monkeypatch.setattr(settings, "themis_payments_mode", "x402")
    monkeypatch.setattr(settings, "themis_public_base_url", "https://themis.example")
    monkeypatch.setattr(settings, "x402_facilitator_url", "https://facilitator.example")
    monkeypatch.setattr(settings, "x402_pay_to", PAY_TO)
    state = {
        "calls": [],
        "verify": httpx.Response(200, json={"isValid": True}),
        "settle": httpx.Response(200, json={"success": True, "transaction": "0xfeed"}),
    }

    def handler(request: httpx.Request) -> httpx.Response:
        action = request.url.path.rsplit("/", 1)[-1]
        state["calls"].append(action)
        reply = state[action]
        return httpx.Response(reply.status_code, content=reply.content)

    real_client = httpx.AsyncClient
    monkeypatch.setattr(
        x402.httpx,
        "AsyncClient",
        lambda **kw: real_client(transport=httpx.MockTransport(handler), **kw),
    )
    return state


def test_disabled_by_default(api) -> None:
    fake = {"rail": "base-usdc", "payer": "nobody", "reference": "made-up", "amount_usd": 99}
    assert api.client.post(URL, json=SHIPMENT, headers=_header(fake)).status_code == 503
    assert api.client.get("/api/v1/metered/pricing").json()["supported_rails"] == []


def test_x402_settles_once_and_blocks_replay(api, facilitator) -> None:
    challenge = api.client.post(URL, json=SHIPMENT, headers=WS)
    assert challenge.status_code == 402
    accepted = challenge.json()["accepts"][0]
    assert accepted["payTo"] == PAY_TO
    assert accepted["resource"] == "https://themis.example" + URL

    paid = api.client.post(URL, json=SHIPMENT, headers=_header(_x402()))
    assert paid.status_code == 200
    assert paid.json()["payment_receipt"]["transaction"] == "0xfeed"
    assert paid.json()["payment_receipt"]["settled"] is True
    assert "X-PAYMENT-RESPONSE" in paid.headers

    replay = api.client.post(URL, json=SHIPMENT, headers=_header(_x402()))
    assert replay.status_code == 402
    assert "already been used" in replay.json()["error"]
    assert facilitator["calls"].count("settle") == 1


@pytest.mark.parametrize(
    "payload",
    [
        {"rail": "base-usdc", "payer": "nobody", "reference": "made-up", "amount_usd": 1.5},
        _x402(value="1499999"),
        _x402(value="-1"),
        _x402(to="0x000000000000000000000000000000000000dEaD"),
        _x402(nonce="0x1"),
        {**_x402(), "network": "base-sepolia"},
    ],
)
def test_bad_payments_never_reach_the_facilitator(api, facilitator, payload) -> None:
    assert api.client.post(URL, json=SHIPMENT, headers=_header(payload)).status_code == 402
    assert facilitator["calls"] == []


def test_invalid_signature_runs_no_audit(api, facilitator) -> None:
    facilitator["verify"] = httpx.Response(200, json={"isValid": False, "invalidReason": "bad"})
    assert api.client.post(URL, json=SHIPMENT, headers=_header(_x402())).status_code == 402
    assert api.store.list_cases(workspace_id=WS["X-Themis-Workspace"]) == []


@pytest.mark.parametrize(
    ("reply", "status", "retry_allowed"),
    [
        (httpx.Response(200, json={"success": False, "errorReason": "insufficient"}), 402, True),
        (httpx.Response(500, json={}), 502, False),
        (httpx.Response(200, json={}), 502, False),
    ],
)
def test_unsettled_payment_releases_no_dossier(
    api, facilitator, reply, status, retry_allowed
) -> None:
    facilitator["settle"] = reply
    assert api.client.post(URL, json=SHIPMENT, headers=_header(_x402())).status_code == status
    assert api.store.list_cases(workspace_id=WS["X-Themis-Workspace"]) == []

    facilitator["settle"] = httpx.Response(200, json={"success": True, "transaction": "0x1"})
    retry = api.client.post(URL, json=SHIPMENT, headers=_header(_x402()))
    assert (retry.status_code == 200) is retry_allowed


@pytest.mark.parametrize("pay_to", ["", "0x000000000000000000000000000000000000dEaD"])
def test_refuses_to_run_without_a_real_recipient(api, facilitator, monkeypatch, pay_to) -> None:
    monkeypatch.setattr(settings, "x402_pay_to", pay_to)
    assert api.client.post(URL, json=SHIPMENT, headers=_header(_x402())).status_code == 503


def test_sandbox_receipts_say_nothing_was_paid(api, monkeypatch) -> None:
    monkeypatch.setattr(settings, "themis_payments_mode", "sandbox")
    test_payment = {"rail": "sandbox", "payer": "me", "reference": "r1", "amount_usd": 1.5}
    ok = api.client.post(URL, json=SHIPMENT, headers=_header(test_payment))
    assert ok.status_code == 200
    assert ok.json()["payment_receipt"]["settled"] is False
    assert api.client.post(URL, json=SHIPMENT, headers=_header(test_payment)).status_code == 402
    nan = {**test_payment, "reference": "r2", "amount_usd": "nan"}
    assert api.client.post(URL, json=SHIPMENT, headers=_header(nan)).status_code == 402
