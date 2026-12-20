"""SQLite persistence and upload validation for Themis cases, dossiers, and encrypted vaults."""

from __future__ import annotations

import base64
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from app.forensics.analyzer import hamming_distance_hex
from app.models.schemas import AttachmentInput

ALLOWED_MIME_TYPES = {
    "image/png",
    "image/jpeg",
    "image/webp",
    "application/pdf",
    "application/json",
    "text/plain",
}
MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024  # 10 MB per file

_DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "themis.db"


def sanitize_filename(filename: str) -> str:
    """Strip directory traversal and unsafe characters from uploaded filenames."""
    base = Path(filename).name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned or "upload.bin"


def validate_attachments(attachments: list[AttachmentInput]) -> list[AttachmentInput]:
    """Validate MIME allowlist, file size cap, and sanitize filenames."""
    validated: list[AttachmentInput] = []
    for att in attachments:
        if att.mime_type not in ALLOWED_MIME_TYPES:
            raise ValueError(
                f"Unsupported MIME type '{att.mime_type}' for '{att.filename}'. "
                f"Allowed: {sorted(ALLOWED_MIME_TYPES)}"
            )
        decoded_size = att.size_bytes or 0
        if att.content_b64:
            try:
                raw = base64.b64decode(att.content_b64, validate=True)
            except Exception as exc:
                raise ValueError(f"Invalid base64 payload for '{att.filename}': {exc}") from exc
            decoded_size = len(raw)
        elif att.text_content:
            decoded_size = len(att.text_content.encode("utf-8"))

        if decoded_size > MAX_ATTACHMENT_BYTES:
            raise ValueError(
                f"Attachment '{att.filename}' exceeds 10 MB limit ({decoded_size} bytes)."
            )

        validated.append(
            att.model_copy(
                update={
                    "filename": sanitize_filename(att.filename),
                    "size_bytes": decoded_size,
                }
            )
        )
    return validated


class CaseStore:
    """Thread-safe SQLite store for PQ-signed dossiers and optional ML-KEM encrypted vaults."""

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or _DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS dossiers (
                    case_id TEXT PRIMARY KEY,
                    workflow TEXT NOT NULL,
                    title TEXT NOT NULL,
                    verdict TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    payload_sha256 TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    dossier_json TEXT NOT NULL,
                    vault_json TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS media_hashes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    role TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    dhash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save_case(
        self,
        signed_dossier: dict[str, Any],
        vault_envelope: dict[str, Any] | None = None,
    ) -> None:
        """Persist a signed dossier and optional ML-KEM-768 vault envelope."""
        sig = signed_dossier.get("signature", {})
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO dossiers (
                    case_id, workflow, title, verdict, risk_score,
                    payload_sha256, created_at, dossier_json, vault_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    signed_dossier["case_id"],
                    signed_dossier["workflow"],
                    signed_dossier["title"],
                    signed_dossier["verdict"],
                    int(signed_dossier["risk_score"]),
                    str(sig.get("payload_sha256", "")),
                    signed_dossier["created_at"],
                    json.dumps(signed_dossier, ensure_ascii=False),
                    json.dumps(vault_envelope, ensure_ascii=False)
                    if vault_envelope is not None
                    else None,
                ),
            )
            conn.commit()

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        """Retrieve stored dossier and optional vault metadata by case_id."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT dossier_json, vault_json FROM dossiers WHERE case_id = ?",
                (case_id,),
            ).fetchone()
        if not row:
            return None
        return {
            "dossier": json.loads(row["dossier_json"]),
            "vault_envelope": json.loads(row["vault_json"])
            if row["vault_json"]
            else None,
        }

    def list_cases(self, limit: int = 50) -> list[dict[str, Any]]:
        """List recent dossiers ordered newest first."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT case_id, workflow, title, verdict, risk_score,
                       payload_sha256, created_at, (vault_json IS NOT NULL) AS has_vault
                FROM dossiers
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            {
                "case_id": row["case_id"],
                "workflow": row["workflow"],
                "title": row["title"],
                "verdict": row["verdict"],
                "risk_score": row["risk_score"],
                "payload_sha256": row["payload_sha256"],
                "created_at": row["created_at"],
                "has_vault_envelope": bool(row["has_vault"]),
            }
            for row in rows
        ]

    def record_media_hashes(
        self,
        case_id: str,
        media_records: list[dict[str, str]],
        created_at: str,
    ) -> None:
        """Persist SHA-256 and 64-bit dHash fingerprints for cross-case fraud detection."""
        if not media_records:
            return
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO media_hashes (case_id, filename, role, sha256, dhash, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        case_id,
                        rec["filename"],
                        rec.get("role", "other"),
                        rec["sha256"],
                        rec.get("dhash", ""),
                        created_at,
                    )
                    for rec in media_records
                ],
            )
            conn.commit()

    def find_duplicate_media(
        self,
        sha256: str,
        dhash: str,
        exclude_case_id: str | None = None,
        max_hamming: int = 6,
    ) -> list[dict[str, Any]]:
        """Find exact SHA-256 or near-duplicate perceptual dHash matches in prior cases."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT case_id, filename, role, sha256, dhash, created_at FROM media_hashes"
            ).fetchall()

        matches: list[dict[str, Any]] = []
        seen_cases: set[str] = set()
        for row in rows:
            prior_case = row["case_id"]
            if exclude_case_id and prior_case == exclude_case_id:
                continue
            if prior_case in seen_cases:
                continue
            if sha256 and row["sha256"] == sha256:
                matches.append(
                    {
                        "case_id": prior_case,
                        "filename": row["filename"],
                        "match_type": "exact_sha256",
                        "hamming_distance": 0,
                    }
                )
                seen_cases.add(prior_case)
            elif dhash and row["dhash"]:
                dist = hamming_distance_hex(dhash, row["dhash"])
                if dist <= max_hamming:
                    matches.append(
                        {
                            "case_id": prior_case,
                            "filename": row["filename"],
                            "match_type": "perceptual_dhash",
                            "hamming_distance": dist,
                        }
                    )
                    seen_cases.add(prior_case)
        return matches

    def delete_case(self, case_id: str) -> bool:
        """Permanently purge a dossier and its associated media_hashes for data deletion requests."""
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM dossiers WHERE case_id = ?", (case_id,))
            conn.execute("DELETE FROM media_hashes WHERE case_id = ?", (case_id,))
            conn.commit()
            return cur.rowcount > 0
