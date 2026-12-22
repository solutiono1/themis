"""One caller must not be able to exhaust the server or the subnet budget."""

import asyncio
import io
import threading
import time

import httpx
import pytest
from PIL import Image

import app.main as main_mod
from app.config import settings
from app.forensics import analyzer
from app.limits import LimitsMiddleware

WS = {"X-Themis-Workspace": "ws_limits_test_workspace"}
SHIPMENT = {
    "supplier_name": "Acme", "origin_country": "DE", "origin_port": "Hamburg",
    "destination_port": "Newark", "shipment_date": "2026-12-15", "declared_value_usd": 1,
}


@pytest.fixture
def fresh(monkeypatch):
    """Rebuild the middleware stack so counters start at zero."""
    monkeypatch.setattr(main_mod.app, "middleware_stack", None)
    yield monkeypatch
    main_mod.app.middleware_stack = None


def test_audits_are_limited_per_caller(api, fresh) -> None:
    fresh.setattr(settings, "railway_environment_id", "abc")
    fresh.setattr(settings, "themis_audits_per_minute", 2)

    def audit(ip):
        headers = {**WS, "X-Real-IP": ip, "Origin": "http://localhost:3000"}
        return api.client.post("/api/v1/audit/shipment", json=SHIPMENT, headers=headers)

    assert [audit("203.0.113.1").status_code for _ in range(3)] == [200, 200, 429]
    blocked = audit("203.0.113.1")
    assert int(blocked.headers["retry-after"]) > 0
    assert blocked.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert audit("203.0.113.2").status_code == 200


def test_total_audits_are_capped_across_callers(api, fresh) -> None:
    fresh.setattr(settings, "railway_environment_id", "abc")
    fresh.setattr(settings, "themis_total_audits_per_hour", 2)
    codes = [
        api.client.post(
            "/api/v1/audit/shipment", json=SHIPMENT, headers={**WS, "X-Real-IP": f"203.0.113.{i}"}
        ).status_code
        for i in range(3)
    ]
    assert codes == [200, 200, 429]
    assert api.client.get("/api/v1/cases", headers=WS).status_code == 200


def test_client_address_cannot_be_spoofed_off_railway(monkeypatch) -> None:
    limits = LimitsMiddleware(None, settings)
    scope = {"client": ("198.51.100.7", 1), "headers": [(b"x-real-ip", b"1.2.3.4")]}
    monkeypatch.setattr(settings, "railway_environment_id", "")
    assert limits._client_key(scope) == "198.51.100.7"
    monkeypatch.setattr(settings, "railway_environment_id", "abc")
    assert limits._client_key(scope) == "1.2.3.4"
    v6 = [{**scope, "headers": [(b"x-real-ip", ip)]} for ip in (b"2001:db8::1", b"2001:db8::ff")]
    assert limits._client_key(v6[0]) == limits._client_key(v6[1])


@pytest.mark.parametrize("chunked", [False, True])
def test_large_bodies_are_refused(api, fresh, chunked) -> None:
    body = b"x" * (3 * 1024 * 1024)
    content = (body[i : i + 65536] for i in range(0, len(body), 65536)) if chunked else body
    assert api.client.post("/api/v1/verify", content=content).status_code == 413


def test_input_counts_and_lengths_are_limited(api) -> None:
    file = {"filename": "a.txt", "mime_type": "text/plain", "text_content": "x"}
    for extra in ({"attachments": [file] * 9}, {"invoice_text": "x" * 100_001}):
        resp = api.client.post("/api/v1/audit/shipment", json={**SHIPMENT, **extra}, headers=WS)
        assert resp.status_code == 422


def test_huge_images_are_not_decoded(monkeypatch) -> None:
    monkeypatch.setattr(analyzer, "MAX_IMAGE_PIXELS", 100)
    monkeypatch.setattr(analyzer, "compute_dhash", lambda img: pytest.fail("decoded"))
    out = io.BytesIO()
    Image.new("RGB", (20, 20)).save(out, "PNG")
    report = analyzer.inspect_image_bytes(out.getvalue(), "big.png")
    assert report["risk_signal"] >= 0.35 and report["dhash"] == ""


def test_slow_signing_does_not_block_other_requests(api, monkeypatch) -> None:
    release = threading.Event()
    real_sign = api.pqc.sign_dossier

    def slow_sign(dossier):
        release.wait(10)
        return real_sign(dossier)

    monkeypatch.setattr(api.pqc, "sign_dossier", slow_sign)

    async def scenario() -> float:
        transport = httpx.ASGITransport(app=main_mod.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            audit = asyncio.create_task(
                client.post("/api/v1/audit/shipment", json=SHIPMENT, headers=WS)
            )
            await asyncio.sleep(0.3)
            started = time.monotonic()
            assert (await client.get("/health")).status_code == 200
            waited = time.monotonic() - started
            assert not audit.done()
            release.set()
            assert (await audit).status_code == 200
            return waited

    assert asyncio.run(scenario()) < 2
