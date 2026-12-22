"""Tests for enterprise batch CSV vessel manifest screening."""

from __future__ import annotations

from fastapi.testclient import TestClient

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
