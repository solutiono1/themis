"""Tests for enterprise batch CSV vessel manifest screening."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.engine.batch import screen_manifest_csv
from app.main import app


def test_batch_csv_manifest_screening() -> None:
    """Batch CSV endpoint flags shell domains and controlled HS codes while approving clean rows."""
    client = TestClient(app)
    csv_payload = (
        "case_ref,supplier_name,supplier_domain,origin_country,origin_port,destination_port,hs_code,description,declared_value_usd\n"
        "MSCU-1001,Shenzhen Nova Optics Co.,novaoptics.com,CN,Yantian,Rotterdam,9031.49,Optical inspection sensors,42500\n"
        "MSCU-1002,Apex Quick-Export Offshore Ltd,apex-fast-cargo.xyz,CN,Ningbo,Hamburg,8507.60,Lithium battery modules,188000\n"
    )
    res = client.post(
        "/api/v1/audit/batch-csv",
        json={"csv_text": csv_payload},
        headers={"X-Themis-Workspace": "ws_batch_test_workspace"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["total_rows"] == 2
    assert body["reject_count"] == 1
    assert body["approve_count"] == 1
    assert body["rows"][0]["case_ref"] == "MSCU-1002"
    assert body["rows"][0]["verdict"] == "REJECT"
    assert body["rows"][1]["verdict"] == "APPROVE"


HEADER = "case_ref,supplier_name,supplier_domain,origin_country,origin_port,destination_port,hs_code,description,declared_value_usd\n"


def _row(**changes) -> str:
    row = {
        "ref": "C-1", "name": "Nordic Valves AB", "domain": "nordicvalves.se", "country": "SE",
        "origin": "Gothenburg", "dest": "Newark", "hs": "8481.80", "goods": "Valves",
        "value": "61200", **changes,
    }
    return ",".join(row.values()) + "\n"


def _screen(row: str) -> dict:
    return screen_manifest_csv(HEADER + row)["rows"][0]


def test_ordinary_row_is_approved() -> None:
    assert _screen(_row())["flags"] == []


def test_oversized_manifest_is_refused_not_truncated() -> None:
    assert screen_manifest_csv(HEADER + _row() * 100)["total_rows"] == 100
    with pytest.raises(ValueError, match="101 rows"):
        screen_manifest_csv(HEADER + _row() * 101)


@pytest.mark.parametrize("hs", ["8507.60", "850760", "8507600000", "8507 60"])
def test_hs_code_format_does_not_matter(hs) -> None:
    row = _screen(_row(hs=hs, goods="Lithium battery packs"))
    assert row["verdict"] == "HOLD_FOR_REVIEW"
    assert any("lithium-ion" in f for f in row["flags"])


@pytest.mark.parametrize("value", ["EUR 300000", "1.250.000", "-300000", "", "inf", "nan", "1e9"])
def test_unreadable_values_are_held(value) -> None:
    row = _screen(_row(value=value))
    assert row["verdict"] == "HOLD_FOR_REVIEW"
    assert any("not a plain USD amount" in f for f in row["flags"])


@pytest.mark.parametrize("value", ["300000", "$300000.00", "USD 300000", "300000 usd", '"300,000"'])
def test_usd_formats_are_read(value) -> None:
    assert _screen(_row(value=value))["declared_value_usd"] == 300000


@pytest.mark.parametrize("row", [_row().strip() + ",EXTRA\n", "C-1,Nordic Valves AB\n"])
def test_misaligned_rows_are_held_without_crashing(row) -> None:
    result = _screen(row)
    assert result["verdict"] != "APPROVE"
    assert any("number of columns" in f for f in result["flags"])


@pytest.mark.parametrize(
    "changes",
    [{"country": "IR"}, {"dest": "Bandar Abbas"}, {"goods": "Uranium ore"},
     {"hs": "950300", "goods": "Lithium battery packs"}],
)
def test_severe_rows_are_rejected(changes) -> None:
    assert _screen(_row(**changes))["verdict"] == "REJECT"


def test_missing_country_is_not_assumed_to_be_china() -> None:
    assert _screen(_row(country=""))["origin_country"] == "UNKNOWN"


def test_wrong_delimiter_is_refused() -> None:
    with pytest.raises(ValueError, match="no recognised columns"):
        screen_manifest_csv((HEADER + _row()).replace(",", ";"))
