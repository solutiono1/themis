"""Tests for PDF extraction, EXIF/C2PA/AI-editor scanning, and cross-case dHash duplicate detection."""

from __future__ import annotations

import base64
import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image, PngImagePlugin
from pypdf import PdfWriter

from app.config import settings
from app.engine.orchestrator import ThemisOrchestrator
from app.forensics.analyzer import inspect_image_bytes, inspect_pdf_bytes
from app.main import app
from app.pqc.service import PQCService
from app.storage.store import CaseStore


def _make_sample_image(seed: int = 1) -> Image.Image:
    """Create a structured 64x64 RGB pattern image so dHash is non-trivial and stable."""
    img = Image.new("RGB", (64, 64))
    px = img.load()
    for y in range(64):
        for x in range(64):
            px[x, y] = (
                (x * 4 + seed * 17) % 256,
                (y * 3 + x * 2) % 256,
                ((x ^ y) * 5) % 256,
            )
    return img


def test_pdf_producer_tamper_detection() -> None:
    """Detect suspicious PDF editing tools (e.g. ILovePDF/Photoshop) in PDF metadata."""
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.add_metadata({"/Producer": "ILovePDF Online Editor", "/Title": "Invoice 991"})
    buf = io.BytesIO()
    writer.write(buf)

    rep = inspect_pdf_bytes(buf.getvalue(), "invoice_991.pdf")
    assert rep["page_count"] == 1
    assert rep["risk_signal"] >= 0.70
    assert any("ilovepdf" in f.lower() for f in rep["flags"])


def test_image_ai_editor_and_c2pa_detection() -> None:
    """Detect AI/Photoshop PNG text chunks and C2PA Content Credentials markers."""
    img = _make_sample_image(seed=2)
    meta = PngImagePlugin.PngInfo()
    meta.add_text("Software", "Adobe Photoshop 2026 (Generative Fill)")
    meta.add_text("Comment", "urn:c2pa:manifest Midjourney v7")
    buf = io.BytesIO()
    img.save(buf, format="PNG", pnginfo=meta)

    rep = inspect_image_bytes(buf.getvalue(), "damage_photo.png")
    assert rep["c2pa_manifest_detected"] is True
    assert "photoshop" in rep["matched_editor_signatures"]
    assert "midjourney" in rep["matched_editor_signatures"]
    assert rep["risk_signal"] >= 0.85
    assert len(rep["dhash"]) == 16


def test_cross_case_perceptual_duplicate_photo_fraud(tmp_path: Path, monkeypatch) -> None:
    """Recompressing the same damage photo (new SHA-256) still triggers cross-case dHash fraud flag."""
    import app.main as main_mod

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

    pqc = PQCService(key_file=tmp_path / "keys.json")
    store = CaseStore(db_path=tmp_path / "themis_forensics.db")
    orch = ThemisOrchestrator(pqc=pqc, store=store)
    monkeypatch.setattr(main_mod, "_pqc_service", pqc)
    monkeypatch.setattr(main_mod, "_case_store", store)
    monkeypatch.setattr(main_mod, "_orchestrator", orch)
    client = TestClient(app, headers={"X-Themis-Workspace": "ws_test_guest_workspace"})

    img = _make_sample_image(seed=7)
    buf1 = io.BytesIO()
    img.save(buf1, format="JPEG", quality=95)
    b64_q95 = base64.b64encode(buf1.getvalue()).decode("ascii")

    buf2 = io.BytesIO()
    img.save(buf2, format="JPEG", quality=55)
    b64_q55 = base64.b64encode(buf2.getvalue()).decode("ascii")
    assert b64_q95 != b64_q55  # Different bytes & SHA-256, same visual image

    base_claim = {
        "claimant_name": "Pacific Freight Co",
        "vendor_name": "Harbor Marine Repair",
        "policy_number": "POL-1001",
        "incident_date": "2026-12-10",
        "incident_location": "Port of Seattle, WA",
        "claimed_cause": "Container corner impact",
        "claimed_amount_usd": 4200.0,
        "line_items": [
            {
                "sku": "REP-01",
                "description": "Corner post weld",
                "hs_code": "",
                "quantity": 1,
                "unit_price_usd": 4200.0,
                "declared_total_usd": 4200.0,
            }
        ],
    }

    # Case 1: Clean first submission
    r1 = client.post(
        "/api/v1/audit/claim",
        json={
            **base_claim,
            "attachments": [
                {
                    "filename": "container_orig.jpg",
                    "mime_type": "image/jpeg",
                    "role": "damage_photo",
                    "content_b64": b64_q95,
                }
            ],
        },
    )
    assert r1.status_code == 200
    d1 = r1.json()["dossier"]
    assert d1["artifact_forensics"]["duplicate_matches"] == []

    # Case 2: Re-submitted recompressed photo under a different policy -> must flag duplicate & escalate
    r2 = client.post(
        "/api/v1/audit/claim",
        json={
            **base_claim,
            "policy_number": "POL-2099",
            "attachments": [
                {
                    "filename": "container_recompressed.jpg",
                    "mime_type": "image/jpeg",
                    "role": "damage_photo",
                    "content_b64": b64_q55,
                }
            ],
        },
    )
    assert r2.status_code == 200
    d2 = r2.json()["dossier"]
    dups = d2["artifact_forensics"]["duplicate_matches"]
    assert len(dups) == 1
    assert dups[0]["matched_case_id"] == d1["case_id"]
    assert dups[0]["match_type"] == "perceptual_dhash"
    assert d2["verdict"] == "ESCALATE_SIU"
    assert any("CROSS-CASE DUPLICATE MEDIA DETECTED" in f for f in d2["flags"])

    # Verify DELETE /api/v1/cases/{case_id} permanently purges dossier & media_hashes
    del_resp = client.delete(f"/api/v1/cases/{d1['case_id']}")
    assert del_resp.status_code == 200
    assert del_resp.json() == {"deleted": True, "case_id": d1["case_id"]}
    assert client.get(f"/api/v1/cases/{d1['case_id']}").status_code == 404


def _encoded(img: Image.Image, fmt: str = "PNG", **options) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format=fmt, **options)
    return buf.getvalue()


def _matches(store: CaseStore, first: bytes, second: bytes) -> list[dict]:
    reports = [inspect_image_bytes(raw, "p.png") for raw in (first, second)]
    record = {"filename": "p.png", "sha256": reports[0]["sha256"], "dhash": reports[0]["dhash"]}
    store.record_media_hashes("THM-1", [record], "2026-12-01", "ws")
    return store.find_duplicate_media(
        sha256=reports[1]["sha256"], dhash=reports[1]["dhash"], workspace_id="ws"
    )


@pytest.mark.parametrize("second", ["black", "white", "gray"])
def test_blank_images_do_not_match_each_other(tmp_path: Path, second) -> None:
    store = CaseStore(db_path=tmp_path / "t.db")
    first = _encoded(Image.new("RGB", (400, 300), "white"))
    other = _encoded(Image.new("RGB", (300, 300), second), "JPEG")
    assert _matches(store, first, other) == []


def test_plain_gradients_do_not_match_each_other(tmp_path: Path) -> None:
    store = CaseStore(db_path=tmp_path / "t.db")
    ramp = Image.linear_gradient("L").rotate(90)
    assert _matches(store, _encoded(ramp), _encoded(ramp.point(lambda v: v // 2))) == []


def test_blank_hashes_stored_before_this_fix_are_ignored(tmp_path: Path) -> None:
    store = CaseStore(db_path=tmp_path / "t.db")
    old = {"filename": "scan.png", "sha256": "a" * 64, "dhash": "0" * 16}
    store.record_media_hashes("THM-OLD", [old], "2026-12-01", "ws")
    assert store.find_duplicate_media(sha256="b" * 64, dhash="0" * 16, workspace_id="ws") == []


def test_the_same_blank_file_is_still_an_exact_match(tmp_path: Path) -> None:
    store = CaseStore(db_path=tmp_path / "t.db")
    blank = _encoded(Image.new("RGB", (40, 30), "white"))
    assert _matches(store, blank, blank)[0]["match_type"] == "exact_sha256"


def test_only_accepted_image_formats_are_decoded() -> None:
    """A TIFF renamed to .png must not reach Pillow's many less-used decoders."""
    report = inspect_image_bytes(_encoded(_make_sample_image(), "TIFF"), "photo.png")
    assert report["dhash"] == "" and report["risk_signal"] >= 0.35
