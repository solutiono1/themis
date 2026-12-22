"""Real file forensics: PDF text extraction, EXIF/C2PA/AI-editor scanning, and 64-bit dHash."""

from __future__ import annotations

import base64
import hashlib
import io
from typing import Any

from PIL import ExifTags, Image
from pypdf import PdfReader

AI_AND_EDITOR_SIGNATURES = (
    "midjourney",
    "dall-e",
    "dalle",
    "stable diffusion",
    "comfyui",
    "automatic1111",
    "adobe firefly",
    "generative fill",
    "adobe photoshop",
    "photoshop",
    "gimp",
    "canva",
    "invokeai",
    "flux.1",
)

# A small file can expand to gigabytes of pixels, so check the size before decoding
MAX_IMAGE_PIXELS = 50_000_000

# Smallest brightness range (0-255) an image needs before it can be compared by look
_MIN_CONTRAST = 10

C2PA_MARKERS = (b"c2pa", b"jumb", b"c2ma", b"urn:c2pa")

SUSPICIOUS_PDF_PRODUCERS = (
    "photoshop",
    "ilovepdf",
    "sejda",
    "canva",
    "smallpdf",
    "pdfescape",
)

_EXIF_TAG_NAMES = {v: k for k, v in ExifTags.TAGS.items()}


def compute_dhash(img: Image.Image) -> str:
    """Compute a 64-bit perceptual difference hash (16 hex chars) resilient to recompression.

    Returns "" for blank or nearly blank images. They have no content to compare, so their
    hashes would match every other blank image.
    """
    gray = img.convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    pixels = list(gray.get_flattened_data())
    if max(pixels) - min(pixels) < _MIN_CONTRAST:
        return ""
    bits = 0
    for row in range(8):
        offset = row * 9
        for col in range(8):
            bits = (bits << 1) | (1 if pixels[offset + col] > pixels[offset + col + 1] else 0)
    return f"{bits:016x}"


def is_distinctive_dhash(dhash: str) -> bool:
    """False for hashes that many unrelated images share, such as blanks and plain gradients."""
    return bool(dhash) and 4 <= int(dhash, 16).bit_count() <= 60


def hamming_distance_hex(h1: str, h2: str) -> int:
    """Compute Hamming distance between two 64-bit hex perceptual hashes."""
    if not h1 or not h2 or len(h1) != len(h2):
        return 64
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def inspect_pdf_bytes(raw: bytes, filename: str) -> dict[str, Any]:
    """Extract text and producer/creator metadata from an uploaded PDF document."""
    flags: list[str] = []
    risk = 0.0
    extracted_text = ""
    page_count = 0
    metadata_out: dict[str, str] = {}

    try:
        reader = PdfReader(io.BytesIO(raw))
        page_count = len(reader.pages)
        chunks: list[str] = []
        for page in reader.pages[:20]:
            chunks.append(page.extract_text() or "")
        extracted_text = "\n".join(chunks).strip()[:16000]

        meta = reader.metadata or {}
        for key in ("/Producer", "/Creator"):
            val = meta.get(key)
            if val:
                metadata_out[key.lstrip("/").lower()] = str(val)

        producer_blob = " ".join(metadata_out.values()).lower()
        for tool in SUSPICIOUS_PDF_PRODUCERS:
            if tool in producer_blob:
                flags.append(
                    f"PDF '{filename}' modified/generated with editing tool '{tool}' (metadata: {metadata_out.get('producer') or metadata_out.get('creator')})"
                )
                risk = max(risk, 0.72)
                break
    except Exception as exc:
        flags.append(f"PDF '{filename}' failed structural parsing ({type(exc).__name__})")
        risk = max(risk, 0.35)

    return {
        "filename": filename,
        "kind": "pdf",
        "sha256": hashlib.sha256(raw).hexdigest(),
        "page_count": page_count,
        "extracted_chars": len(extracted_text),
        "extracted_text": extracted_text,
        "metadata": metadata_out,
        "flags": flags,
        "risk_signal": risk,
    }


def inspect_image_bytes(raw: bytes, filename: str) -> dict[str, Any]:
    """Run EXIF, PNG info, C2PA/JUMBF, AI-editor signature scan, and 64-bit dHash on an image."""
    flags: list[str] = []
    risk = 0.0
    sha256 = hashlib.sha256(raw).hexdigest()
    dhash = ""
    width = 0
    height = 0
    fmt = ""
    exif_summary: dict[str, str] = {}
    c2pa_present = any(marker in raw.lower() for marker in C2PA_MARKERS)

    searchable_meta_parts: list[str] = []

    try:
        with Image.open(io.BytesIO(raw), formats=("PNG", "JPEG", "WEBP")) as img:
            width, height = img.size
            fmt = str(img.format or "")
            if width * height > MAX_IMAGE_PIXELS:
                raise Image.DecompressionBombError("too many pixels")
            dhash = compute_dhash(img)

            # Collect PNG text chunks / info metadata
            for k, v in (img.info or {}).items():
                if isinstance(v, (str, bytes)):
                    val_str = v.decode("utf-8", errors="ignore") if isinstance(v, bytes) else v
                    searchable_meta_parts.append(f"{k}:{val_str}")
                    if k.lower() in {"software", "parameters", "prompt", "comment", "description"}:
                        exif_summary[k.lower()] = val_str[:180]

            # Collect EXIF tags if present
            exif = img.getexif()
            if exif:
                for label in ("Make", "Model", "Software", "DateTime", "DateTimeOriginal"):
                    tag_id = _EXIF_TAG_NAMES.get(label)
                    if tag_id and tag_id in exif:
                        val_str = str(exif[tag_id]).strip()
                        exif_summary[label.lower()] = val_str[:180]
                        searchable_meta_parts.append(val_str)
    except Exception as exc:
        flags.append(f"Image '{filename}' could not be decoded cleanly ({type(exc).__name__})")
        risk = max(risk, 0.35)

    # Also scan first 64 KB of raw header/XMP/comment bytes for embedded generator tags
    header_text = raw[:65536].decode("latin-1", errors="ignore").lower()
    meta_blob = (" ".join(searchable_meta_parts)).lower() + " " + header_text

    matched_tools = [tool for tool in AI_AND_EDITOR_SIGNATURES if tool in meta_blob]
    if matched_tools:
        flags.append(
            f"Image '{filename}' contains AI/editing metadata signature(s): {', '.join(matched_tools[:3])}"
        )
        risk = max(risk, 0.88)

    if c2pa_present and matched_tools:
        flags.append(
            f"C2PA Content Credentials manifest present on '{filename}' alongside AI/editor markers (EU AI Act Art. 50)"
        )

    return {
        "filename": filename,
        "kind": "image",
        "format": fmt,
        "dimensions": f"{width}x{height}" if width and height else None,
        "sha256": sha256,
        "dhash": dhash,
        "c2pa_manifest_detected": c2pa_present,
        "exif_summary": exif_summary,
        "matched_editor_signatures": matched_tools,
        "flags": flags,
        "risk_signal": risk,
    }


def analyze_case_attachments(
    attachments: list[dict[str, Any]],
    find_duplicates_fn: Any | None = None,
) -> dict[str, Any]:
    """Run deterministic PDF/image forensics and cross-case perceptual duplicate checks."""
    file_reports: list[dict[str, Any]] = []
    extracted_pdf_texts: list[str] = []
    media_to_record: list[dict[str, str]] = []
    duplicate_matches: list[dict[str, Any]] = []
    flags: list[str] = []
    max_risk = 0.0

    for att in attachments:
        b64 = att.get("content_b64")
        if not b64:
            continue
        raw = base64.b64decode(b64)
        mime = str(att.get("mime_type") or "")
        filename = str(att.get("filename") or "upload.bin")
        role = str(att.get("role") or "other")

        if mime == "application/pdf":
            rep = inspect_pdf_bytes(raw, filename)
            if rep["extracted_text"]:
                extracted_pdf_texts.append(f"[PDF:{filename}]\n{rep['extracted_text']}")
            flags.extend(rep["flags"])
            max_risk = max(max_risk, float(rep["risk_signal"]))
            file_reports.append({k: v for k, v in rep.items() if k != "extracted_text"})
        elif mime.startswith("image/"):
            rep = inspect_image_bytes(raw, filename)
            flags.extend(rep["flags"])
            max_risk = max(max_risk, float(rep["risk_signal"]))

            if find_duplicates_fn and (rep["sha256"] or rep["dhash"]):
                matches = find_duplicates_fn(sha256=rep["sha256"], dhash=rep["dhash"])
                for m in matches:
                    match_info = {
                        "filename": filename,
                        "matched_case_id": m["case_id"],
                        "matched_filename": m["filename"],
                        "match_type": m["match_type"],
                        "hamming_distance": m["hamming_distance"],
                    }
                    duplicate_matches.append(match_info)
                    flags.append(
                        f"CROSS-CASE DUPLICATE MEDIA DETECTED: '{filename}' matches prior case "
                        f"{m['case_id']} ('{m['matched_filename'] if 'matched_filename' in m else m['filename']}', "
                        f"{m['match_type']}, hamming={m['hamming_distance']})"
                    )
                    max_risk = max(max_risk, 0.94)

            media_to_record.append(
                {
                    "filename": filename,
                    "role": role,
                    "sha256": rep["sha256"],
                    "dhash": rep["dhash"],
                }
            )
            file_reports.append(rep)

    return {
        "files_inspected": len(file_reports),
        "extracted_pdf_text": "\n\n".join(extracted_pdf_texts),
        "file_reports": file_reports,
        "duplicate_matches": duplicate_matches,
        "media_to_record": media_to_record,
        "flags": flags,
        "risk_signal": round(max_risk, 2),
    }
