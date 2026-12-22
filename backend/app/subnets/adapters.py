"""Concrete adapters for all Bittensor subnets orchestrated by Themis."""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from typing import Any

import httpx

from app.config import settings
from app.subnets.base import SubnetAdapter, minimize_for_osint
from app.subnets.osint import (
    adverse_mentions,
    core_name,
    incident_is_corroborated,
    incident_window,
    incident_words,
    place_name,
)

# A web or social mention is a lead for a person to check, not proof
_ADVERSE_MENTION_RISK = 0.60
_NOT_CORROBORATED_RISK = 0.40


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Parse JSON from raw or markdown-fenced LLM output safely."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(0)
    return json.loads(cleaned)


class SomaBittsAdapter(SubnetAdapter):
    """SN114 (SOMA / Bitts.io): Context compression for multi-page packets and claim narratives."""

    subnet_id = "SN114"
    subnet_name = "SOMA / Bitts.io"
    role = "Context Compression & Packet Reduction"
    requires_tee = True
    estimated_live_usd = 0.004
    web2_baseline_usd = 0.35

    def has_live_key(self) -> bool:
        return bool(settings.bitts_api_key)

    async def execute_live(self, context: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("SN114 has no public endpoint yet")


class SayGMAdapter(SubnetAdapter):
    """SN28 (SayGM): Phala Intel TDX TEE confidential reasoning & multimodal media forensics."""

    subnet_id = "SN28"
    subnet_name = "SayGM"
    role = "Phala TEE Forensics & Multimodal Inspection"
    requires_tee = True
    estimated_live_usd = 0.012
    web2_baseline_usd = 3.50

    def has_live_key(self) -> bool:
        return bool(settings.saygm_api_key)

    async def execute_live(self, context: dict[str, Any]) -> dict[str, Any]:
        image_parts = [
            {
                "type": "image_url",
                "image_url": {"url": f"data:{att['mime_type']};base64,{att['content_b64']}"},
            }
            for att in context.get("attachments", [])[:2]
            if att.get("mime_type", "").startswith("image/") and att.get("content_b64")
        ]

        safe_case_summary = {
            k: v
            for k, v in context.items()
            if k not in {"attachments"}
        }
        attachment_meta = [
            {
                "filename": att.get("filename"),
                "role": att.get("role"),
                "mime_type": att.get("mime_type"),
                "notes": att.get("text_content") or "",
            }
            for att in context.get("attachments", [])
        ]

        instruction = (
            "You are a forensic trade compliance and cargo insurance adjudicator. "
            "Analyze the case data, attachment metadata, and any attached images for: "
            "(1) synthetic/edited document or damage photo anomalies, "
            "(2) wire-diversion / shell-company / offshore payment red flags, "
            "(3) contradiction between claimed cause and invoice/items. "
            "Respond ONLY with valid JSON containing keys: "
            "risk_signal (float 0.0 to 1.0), confidence (float 0.0 to 1.0), "
            "summary (concise 1-sentence string), flags (list of concise red-flag strings). "
            "Never repeat personal names, addresses, policy numbers or bank details."
        )
        prompt_text = (
            f"{instruction}\n\nCASE: {json.dumps(safe_case_summary)}\n"
            f"ATTACHMENTS_META: {json.dumps(attachment_meta)}"
        )

        if image_parts:
            model = "claude-sonnet-5"
            user_content: Any = [{"type": "text", "text": prompt_text}, *image_parts]
        else:
            model = settings.saygm_model or "gpt-6-luna"
            user_content = prompt_text

        async with httpx.AsyncClient(timeout=settings.themis_subnet_timeout_seconds) as client:
            resp = await client.post(
                f"{settings.saygm_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {settings.saygm_api_key}"},
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": user_content}],
                    "temperature": 0.1,
                    "max_tokens": 900,
                },
            )
            resp.raise_for_status()
            data = resp.json()

        raw_content = data["choices"][0]["message"]["content"]
        try:
            parsed = _extract_json_object(raw_content)
        except Exception:
            parsed = {
                "risk_signal": 0.35,
                "confidence": 0.80,
                "summary": "SayGM returned an unstructured answer; review manually.",
                "flags": [],
            }
        risk_signal = max(0.0, min(1.0, float(parsed.get("risk_signal", 0.2))))
        confidence = max(0.0, min(1.0, float(parsed.get("confidence", 0.9))))
        return {
            "confidence": confidence,
            "risk_signal": round(risk_signal, 2),
            "summary": str(parsed.get("summary", "SayGM analysis completed.")),
            "flags": [str(f) for f in parsed.get("flags", [])],
            "findings": {
                "attestation_verified": False,
                "model": model,
                "vision_images_analyzed": len(image_parts),
            },
        }


class TargonAdapter(SubnetAdapter):
    """SN4 (Targon): Confidential compute availability check."""

    subnet_id = "SN4"
    subnet_name = "Targon"
    role = "Confidential Compute Availability"
    requires_tee = True
    estimated_live_usd = 0.008
    web2_baseline_usd = 2.20

    def has_live_key(self) -> bool:
        return bool(settings.targon_api_key)

    async def execute_live(self, context: dict[str, Any]) -> dict[str, Any]:
        base = settings.targon_base_url.rstrip("/")
        headers = {"Authorization": f"Bearer {settings.targon_api_key}"}

        async with httpx.AsyncClient(timeout=settings.themis_subnet_timeout_seconds) as client:
            orgs_resp = await client.get(f"{base}/orgs", headers=headers)
            orgs_resp.raise_for_status()
            regions_resp = await client.get(f"{base}/region", headers=headers)
            regions_resp.raise_for_status()

        regions = [r.get("display_name") for r in regions_resp.json() if isinstance(r, dict)]
        return {
            "confidence": 1.0,
            "risk_signal": 0.0,
            "summary": "Targon API is reachable. No case data was sent and no enclave was verified.",
            "flags": [],
            "findings": {"active_regions": regions, "attestation_verified": False},
        }


class ChutesAdapter(SubnetAdapter):
    """SN64 (Chutes): Serverless TEE LLM line-item arithmetic, HS code & damage/cost audit."""

    subnet_id = "SN64"
    subnet_name = "Chutes"
    role = "TEE Line-Item, HS-Code & Cost Audit"
    requires_tee = True
    estimated_live_usd = 0.008
    web2_baseline_usd = 1.80

    def has_live_key(self) -> bool:
        return bool(settings.chutes_api_key)

    async def execute_live(self, context: dict[str, Any]) -> dict[str, Any]:
        prompt = (
            "You are a trade compliance and cargo claim auditor. "
            "Inspect the JSON case data for line-item arithmetic errors, HS code mismatches "
            "(e.g. hazardous lithium batteries classified as plastic), or inflated repair totals. "
            "Return strict JSON with keys: risk_signal (0..1), flags (list of strings), summary (string). "
            "Never repeat personal names, addresses, policy numbers or bank details.\n"
            f"DATA: {json.dumps({k: v for k, v in context.items() if k != 'attachments'})}"
        )
        async with httpx.AsyncClient(timeout=settings.themis_subnet_timeout_seconds) as client:
            resp = await client.post(
                "https://llm.chutes.ai/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.chutes_api_key}"},
                json={
                    "model": "deepseek-ai/DeepSeek-V4.1-Flash-1214-TEE",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                    "max_tokens": 900,
                },
            )
            resp.raise_for_status()
            data = resp.json()
        content = data["choices"][0]["message"]["content"]
        parsed = _extract_json_object(content)
        risk = max(0.0, min(1.0, float(parsed.get("risk_signal", 0.2))))
        return {
            "confidence": 0.94,
            "risk_signal": round(risk, 2),
            "summary": str(parsed.get("summary", "Chutes SN64 audit completed.")),
            "flags": [str(f) for f in parsed.get("flags", [])],
            "findings": {
                "llm_model": "deepseek-ai/DeepSeek-V4.1-Flash-1214-TEE",
                "attestation_verified": False,
            },
        }


class DesearchAdapter(SubnetAdapter):
    """SN22 (Desearch): Real-time web, weather/incident, and supplier legitimacy corroboration."""

    subnet_id = "SN22"
    subnet_name = "Desearch"
    role = "Live Web, Incident & Supplier Corroboration"
    requires_tee = False
    estimated_live_usd = 0.010
    web2_baseline_usd = 2.00

    def has_live_key(self) -> bool:
        return bool(settings.desearch_api_key)

    async def execute_live(self, context: dict[str, Any]) -> dict[str, Any]:
        query_ctx = minimize_for_osint(context)
        is_shipment = query_ctx["workflow"] == "shipment_audit"
        entity = query_ctx["entity_name"] if is_shipment else query_ctx["vendor_name"]
        events = [] if is_shipment else incident_words(query_ctx["claimed_cause"])
        if events:
            q = f"{place_name(query_ctx['location'])} {query_ctx['date']} {' '.join(events)}"
        elif entity:
            q = f'"{core_name(entity)}" {query_ctx.get("entity_domain", "")} reviews complaints'
        else:
            raise ValueError("Nothing to search for: no known event type and no vendor name")

        async with httpx.AsyncClient(timeout=settings.themis_subnet_timeout_seconds) as client:
            resp = await client.get(
                "https://api.desearch.ai/web",
                params={"query": q},
                headers={"Authorization": settings.desearch_api_key, "Accept": "application/json"},
            )
            resp.raise_for_status()
            body = resp.json()

        items = body.get("data", []) if isinstance(body, dict) else (body if isinstance(body, list) else [])
        items = [item for item in items if isinstance(item, dict)][:10]
        texts = [f"{item.get('title') or ''} {item.get('snippet') or ''}".strip() for item in items]
        links = [str(item.get("link") or item.get("url") or "") for item in items]
        flags: list[str] = []
        risk = 0.10
        adverse = adverse_mentions(entity, texts)
        if adverse:
            flags.append(f"Possible adverse web mention of '{core_name(entity)}'; check the source")
            risk = _ADVERSE_MENTION_RISK
        elif events and not incident_is_corroborated(
            query_ctx["claimed_cause"], query_ctx["location"], texts
        ):
            flags.append(
                f"No web result confirmed {' or '.join(events)} at {query_ctx['location']}; "
                "check official weather or incident records"
            )
            risk = _NOT_CORROBORATED_RISK

        return {
            "confidence": 0.90,
            "risk_signal": risk,
            "summary": f"Queried live Desearch SN22 web index ({len(items)} result(s) retrieved).",
            "flags": flags,
            "findings": {
                "minimized_query": query_ctx,
                "query_string": q,
                "sample_snippets": [text[:300] for text in (adverse or texts)[:3]],
                "sources": [link for link in links if link.startswith("https://")][:5],
            },
        }


class DataUniverseAdapter(SubnetAdapter):
    """SN13 (Macrocosmos Data Universe): Live HTTP/2 adverse-media sweep of X."""

    subnet_id = "SN13"
    subnet_name = "Data Universe"
    role = "Live Social & Adverse Media Sweep"
    requires_tee = False
    estimated_live_usd = 0.009
    web2_baseline_usd = 2.50

    def has_live_key(self) -> bool:
        return bool(settings.macrocosmos_api_key)

    async def execute_live(self, context: dict[str, Any]) -> dict[str, Any]:
        query_ctx = minimize_for_osint(context)
        entity = ""
        if query_ctx["workflow"] == "shipment_audit":
            entity = query_ctx["entity_name"]
            keywords = [core_name(entity)]
            end = datetime.now(timezone.utc).date()
            start = end - timedelta(days=30)
        else:
            events = incident_words(query_ctx["claimed_cause"])
            start, end = incident_window(query_ctx["date"])
            if events:
                keywords = [place_name(query_ctx["location"]), events[0]]
            elif query_ctx["vendor_name"]:
                entity = query_ctx["vendor_name"]
                keywords = [core_name(entity)]
            else:
                raise ValueError("Nothing to search for: no known event type and no vendor name")

        async with httpx.AsyncClient(
            timeout=settings.themis_subnet_timeout_seconds,
            http2=True,
        ) as client:
            resp = await client.post(
                "https://constellation.api.cloud.macrocosmos.ai/sn13.v1.Sn13Service/OnDemandData",
                headers={
                    "Authorization": f"Bearer {settings.macrocosmos_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "source": "X",
                    "keywords": keywords,
                    "start_date": start.isoformat(),
                    "end_date": end.isoformat(),
                    "limit": 10,
                    "keyword_mode": "all",
                },
            )
            resp.raise_for_status()
            body = resp.json()

        posts = body.get("data", []) if isinstance(body, dict) else []
        texts = [str(p.get("text", "")) for p in posts if isinstance(p, dict)]

        flags: list[str] = []
        risk = 0.10
        if adverse_mentions(entity, texts):
            flags.append(f"Possible adverse post on X about '{core_name(entity)}'; check the source")
            risk = _ADVERSE_MENTION_RISK

        return {
            "confidence": 0.88,
            "risk_signal": risk,
            "summary": f"Queried live Macrocosmos SN13 X stream ({len(posts)} live post(s) inspected).",
            "flags": flags,
            "findings": {
                "minimized_query": query_ctx,
                "keywords_used": keywords,
                "search_window": [start.isoformat(), end.isoformat()],
                "posts_count": len(posts),
                "sample_posts": [
                    {"datetime": p.get("datetime"), "text": str(p.get("text", ""))[:180]}
                    for p in posts[:3]
                    if isinstance(p, dict)
                ],
            },
        }


class BlockmachineAdapter(SubnetAdapter):
    """SN19 (Blockmachine): Keyless decentralized Bittensor Finney JSON-RPC state anchor."""

    subnet_id = "SN19"
    subnet_name = "Blockmachine"
    role = "Decentralized Bittensor Block State Anchor"
    requires_tee = False
    estimated_live_usd = 0.001
    web2_baseline_usd = 0.25

    def has_live_key(self) -> bool:
        return bool(settings.blockmachine_rpc_url)

    async def execute_live(self, context: dict[str, Any]) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=settings.themis_subnet_timeout_seconds) as client:
            resp = await client.post(
                settings.blockmachine_rpc_url,
                json={"jsonrpc": "2.0", "id": 1, "method": "chain_getHeader", "params": []},
            )
            resp.raise_for_status()
            payload = resp.json()

        header = payload.get("result", {})
        block_hex = str(header.get("number", "0x0"))
        block_number = int(block_hex, 16)
        return {
            "confidence": 0.99,
            "risk_signal": 0.0,
            "summary": f"Anchored audit window to live Bittensor Finney block #{block_number:,} via SN19 Blockmachine.",
            "flags": [],
            "findings": {
                "chain": "Bittensor Finney",
                "block_number": block_number,
                "block_hex": block_hex,
                "parent_hash": header.get("parentHash"),
                "state_root": header.get("stateRoot"),
                "rpc_endpoint": settings.blockmachine_rpc_url,
            },
        }


class AlphaRidgeAdapter(SubnetAdapter):
    """SN45 (AlphaRidge): Real-time trade, port congestion & commodity disruption signals."""

    subnet_id = "SN45"
    subnet_name = "AlphaRidge"
    role = "Trade Corridor & Port Disruption Signals"
    requires_tee = False
    estimated_live_usd = 0.006
    web2_baseline_usd = 1.65

    def has_live_key(self) -> bool:
        return bool(settings.alpharidge_api_key)

    async def execute_live(self, context: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("SN45 has no live integration yet")
