"""A slow subnet must not hold up the audit or look like a finished check."""

import asyncio
import time

import httpx
import pytest

from app.subnets import adapters


@pytest.fixture
def sn13(monkeypatch):
    monkeypatch.setattr(adapters.settings, "macrocosmos_api_key", "k")
    monkeypatch.setattr(adapters.settings, "themis_subnet_timeout_seconds", 5.0)
    monkeypatch.setattr(adapters.settings, "themis_sn13_timeout_seconds", 0.1)
    return adapters.DataUniverseAdapter()


def test_sn13_uses_its_own_shorter_limit(sn13, monkeypatch) -> None:
    async def slow(self, context):
        await asyncio.sleep(3)

    monkeypatch.setattr(adapters.DataUniverseAdapter, "execute_live", slow)
    start = time.perf_counter()
    result = asyncio.run(sn13.run({}))
    assert time.perf_counter() - start < 1
    assert (result.mode, result.status) == ("fallback", "degraded")
    assert result.summary.startswith("Not completed. No answer within 0.1 seconds.")
    assert "does not prove there are none" in result.findings["fallback_reason"]
    assert result.risk_signal == result.estimated_usd_cost == 0


def test_http_read_timeout_is_explained_too(sn13, monkeypatch) -> None:
    async def slow(self, context):
        raise httpx.ReadTimeout("")

    monkeypatch.setattr(adapters.DataUniverseAdapter, "execute_live", slow)
    result = asyncio.run(sn13.run({}))
    assert result.mode == "fallback"
    assert "No answer within 0.1 seconds" in result.summary


def test_other_subnets_keep_the_general_limit(sn13) -> None:
    assert adapters.SayGMAdapter().timeout_seconds == 5.0
