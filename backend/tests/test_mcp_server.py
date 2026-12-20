"""Tests for native themis-mcp JSON-RPC 2.0 Model Context Protocol server."""

import asyncio
import json
from pathlib import Path

from app.config import settings
from app.mcp_server import ThemisMCPServer
from app.pqc.service import PQCService
from app.storage.store import CaseStore


def test_mcp_initialize_list_audit_verify_and_cases(tmp_path: Path, monkeypatch) -> None:
    """Verify MCP initialize, tools/list, shipment audit, dossier verification, and case listing."""
    for attr in (
        "saygm_api_key",
        "macrocosmos_api_key",
        "targon_api_key",
        "desearch_api_key",
        "chutes_api_key",
        "alpharidge_api_key",
        "bitts_api_key",
        "blockmachine_rpc_url",
    ):
        monkeypatch.setattr(settings, attr, "")

    server = ThemisMCPServer(
        pqc=PQCService(key_file=tmp_path / "keys.json"),
        store=CaseStore(db_path=tmp_path / "mcp.db"),
    )

    init_resp = asyncio.run(server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"}))
    assert init_resp is not None
    assert init_resp["result"]["serverInfo"]["name"] == "themis-mcp"

    list_resp = asyncio.run(server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}))
    assert list_resp is not None
    tool_names = {t["name"] for t in list_resp["result"]["tools"]}
    assert tool_names == {
        "themis_audit_shipment",
        "themis_audit_claim",
        "themis_verify_dossier",
        "themis_list_cases",
    }

    audit_resp = asyncio.run(
        server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "themis_audit_shipment",
                    "arguments": {
                        "supplier_name": "Delta Precision Photonics",
                        "origin_country": "CN",
                        "origin_port": "Yantian",
                        "destination_port": "Rotterdam",
                        "shipment_date": "2026-12-18",
                        "declared_value_usd": 12000,
                    },
                },
            }
        )
    )
    assert audit_resp is not None
    assert audit_resp["result"]["isError"] is False
    audit_data = json.loads(audit_resp["result"]["content"][0]["text"])
    dossier = audit_data["dossier"]
    assert dossier["signature"]["algorithm"] == "Ed25519+ML-DSA-65"

    verify_resp = asyncio.run(
        server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "themis_verify_dossier", "arguments": {"dossier": dossier}},
            }
        )
    )
    assert verify_resp is not None
    verify_data = json.loads(verify_resp["result"]["content"][0]["text"])
    assert verify_data["valid"] is True

    cases_resp = asyncio.run(
        server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "themis_list_cases", "arguments": {"limit": 5}},
            }
        )
    )
    assert cases_resp is not None
    cases_data = json.loads(cases_resp["result"]["content"][0]["text"])
    assert len(cases_data["cases"]) == 1
    assert cases_data["cases"][0]["case_id"] == dossier["case_id"]
