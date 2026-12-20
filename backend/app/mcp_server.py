"""Native Model Context Protocol (MCP) stdio server for Themis.

Exposes Themis trade compliance, cargo claim adjudication, and NIST PQC verification
as first-class MCP tools for Claude Desktop, Cursor, and enterprise AI agents.

Run:
    python -m app.mcp_server
"""

from __future__ import annotations

import asyncio
import json
import sys
from typing import Any

from app.engine.orchestrator import ThemisOrchestrator
from app.models.schemas import ClaimAuditInput, ShipmentAuditInput
from app.pqc.service import PQCService
from app.storage.store import CaseStore

MCP_PROTOCOL_VERSION = "2024-11-05"

TOOLS: list[dict[str, Any]] = [
    {
        "name": "themis_audit_shipment",
        "description": (
            "Run a Pre-Shipment & Customs Gate audit across 8 Bittensor subnets "
            "(TEE forensics, confidential compute, live social/web corroboration, Finney block anchor) "
            "and return a NIST ML-DSA-65 + Ed25519 PQ-signed dossier."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "supplier_name": {"type": "string"},
                "supplier_domain": {"type": "string"},
                "origin_country": {"type": "string"},
                "origin_port": {"type": "string"},
                "destination_port": {"type": "string"},
                "shipment_date": {"type": "string"},
                "declared_value_usd": {"type": "number"},
                "invoice_text": {"type": "string"},
                "line_items": {"type": "array", "items": {"type": "object"}},
                "attachments": {"type": "array", "items": {"type": "object"}},
                "enforce_tee": {"type": "boolean", "default": True},
                "encrypt_vault": {"type": "boolean", "default": True},
            },
            "required": [
                "supplier_name",
                "origin_country",
                "origin_port",
                "destination_port",
                "shipment_date",
                "declared_value_usd",
            ],
        },
    },
    {
        "name": "themis_audit_claim",
        "description": (
            "Run a Post-Delivery Cargo & Damage Claim audit across 8 Bittensor subnets "
            "with EXIF/C2PA/perceptual-hash duplicate fraud checks and return a PQ-signed dossier."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "claimant_name": {"type": "string"},
                "vendor_name": {"type": "string"},
                "policy_number": {"type": "string"},
                "incident_date": {"type": "string"},
                "incident_location": {"type": "string"},
                "claimed_cause": {"type": "string"},
                "claimed_amount_usd": {"type": "number"},
                "claim_narrative": {"type": "string"},
                "repair_invoice_text": {"type": "string"},
                "line_items": {"type": "array", "items": {"type": "object"}},
                "attachments": {"type": "array", "items": {"type": "object"}},
                "enforce_tee": {"type": "boolean", "default": True},
                "encrypt_vault": {"type": "boolean", "default": True},
            },
            "required": [
                "claimant_name",
                "policy_number",
                "incident_date",
                "incident_location",
                "claimed_cause",
                "claimed_amount_usd",
            ],
        },
    },
    {
        "name": "themis_verify_dossier",
        "description": (
            "Verify the canonical SHA-256 digest and hybrid Ed25519 + NIST FIPS 204 ML-DSA-65 "
            "signature of any Themis PQ-signed dossier JSON."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "dossier": {"type": "object", "description": "Signed Themis dossier JSON object"},
            },
            "required": ["dossier"],
        },
    },
    {
        "name": "themis_list_cases",
        "description": "List recent PQ-sealed shipment and cargo claim dossiers stored in Themis.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "default": 20},
            },
        },
    },
]


class ThemisMCPServer:
    """Stateless JSON-RPC 2.0 dispatcher for Model Context Protocol requests."""

    def __init__(
        self,
        orchestrator: ThemisOrchestrator | None = None,
        pqc: PQCService | None = None,
        store: CaseStore | None = None,
    ) -> None:
        self.pqc = pqc or PQCService()
        self.store = store or CaseStore()
        self.orchestrator = orchestrator or ThemisOrchestrator(pqc=self.pqc, store=self.store)

    async def handle_request(self, req: dict[str, Any]) -> dict[str, Any] | None:
        """Process a single JSON-RPC 2.0 MCP message and return response dict (or None for notifications)."""
        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}

        if method == "notifications/initialized":
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": MCP_PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "themis-mcp", "version": "0.2.0"},
                },
            }

        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": TOOLS},
            }

        if method == "tools/call":
            tool_name = str(params.get("name", ""))
            args = params.get("arguments") or {}
            try:
                output = await self._dispatch_tool(tool_name, args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {"type": "text", "text": json.dumps(output, indent=2, ensure_ascii=False)}
                        ],
                        "isError": False,
                    },
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Tool error ({tool_name}): {exc}"}],
                        "isError": True,
                    },
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    async def _dispatch_tool(self, name: str, args: dict[str, Any]) -> Any:
        if name == "themis_audit_shipment":
            return await self.orchestrator.run_shipment_audit(ShipmentAuditInput(**args))
        if name == "themis_audit_claim":
            return await self.orchestrator.run_claim_audit(ClaimAuditInput(**args))
        if name == "themis_verify_dossier":
            return self.pqc.verify_dossier(args["dossier"])
        if name == "themis_list_cases":
            limit = int(args.get("limit", 20))
            return {"cases": self.store.list_cases(limit=min(max(limit, 1), 100))}
        raise ValueError(f"Unknown MCP tool: {name}")


async def run_stdio() -> None:
    """Read newline-delimited JSON-RPC messages from stdin and write responses to stdout."""
    server = ThemisMCPServer()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()
            continue

        resp = await server.handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    asyncio.run(run_stdio())
