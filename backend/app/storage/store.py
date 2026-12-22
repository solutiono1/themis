"""Dual-backend persistence (SQLite + PostgreSQL) with per-workspace isolation."""

from __future__ import annotations

import base64
import json
import logging
import re
import sqlite3
import ssl
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from app.config import settings
from app.forensics.analyzer import hamming_distance_hex, is_distinctive_dhash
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
DEFAULT_WORKSPACE_ID = "default"

# Public CA certificates that sign Supabase database servers (valid to 2031 and 2035)
_SUPABASE_CA_FILE = Path(__file__).with_name("certs") / "supabase-ca.pem"

logger = logging.getLogger(__name__)

_PAYMENT_RECEIPTS_DDL = """
CREATE TABLE IF NOT EXISTS payment_receipts (
    payment_id TEXT PRIMARY KEY,
    workflow TEXT NOT NULL,
    status TEXT NOT NULL,
    transaction_ref TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
)
"""


def sanitize_workspace_id(workspace_id: str | None) -> str:
    """Normalize and constrain X-Themis-Workspace header values."""
    if not workspace_id:
        return DEFAULT_WORKSPACE_ID
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "", workspace_id.strip())[:64]
    return cleaned or DEFAULT_WORKSPACE_ID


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


def _is_private_host(host: str) -> bool:
    """True for a database on this machine or on Railway's or Docker's private network."""
    return "." not in host or host.startswith("127.") or host.endswith(".railway.internal")


def build_db_ssl_context(host: str, sslmode: str) -> ssl.SSLContext | None:
    """Return a TLS context that checks the server's certificate and hostname.

    Private hosts may use plain connections. DATABASE_SSL_INSECURE=true turns the check off.
    """
    if _is_private_host(host) and sslmode in {"", "disable", "allow", "prefer"}:
        return None
    if settings.database_ssl_insecure:
        logger.warning("DATABASE_SSL_INSECURE is on: the database server is not being verified")
        if sslmode == "disable":
            return None
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        return context
    if sslmode == "disable":
        raise ValueError("DATABASE_URL turns TLS off for a database on a public host")

    context = ssl.create_default_context()
    if host.endswith((".supabase.com", ".supabase.co")):
        context.load_verify_locations(cafile=_SUPABASE_CA_FILE)
    # Supabase's own CA predates the stricter checks that Python 3.13 turns on by default
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    if settings.database_ssl_root_cert:
        context.load_verify_locations(cafile=settings.database_ssl_root_cert)
    return context


def _connect_postgres(database_url: str) -> Any:
    """Open a pure-Python pg8000 DB-API connection supporting Neon/Supabase TLS URLs."""
    import pg8000.dbapi

    parsed = urlparse(database_url)
    host = parsed.hostname or "localhost"
    sslmode = (parse_qs(parsed.query).get("sslmode") or [""])[0].lower()

    return pg8000.dbapi.connect(
        user=unquote(parsed.username or ""),
        password=unquote(parsed.password or ""),
        host=host,
        port=parsed.port or 5432,
        database=unquote((parsed.path or "").lstrip("/")),
        ssl_context=build_db_ssl_context(host, sslmode),
        timeout=15,
    )


class CaseStore:
    """Workspace-isolated store supporting local SQLite and hosted PostgreSQL (Neon/Supabase)."""

    def __init__(
        self,
        db_path: Path | None = None,
        database_url: str | None = None,
    ) -> None:
        self.database_url = (database_url or "").strip()
        self._is_postgres = self.database_url.startswith(("postgres://", "postgresql://"))
        self.backend_kind = "postgres" if self._is_postgres else "sqlite"
        self.db_path = db_path or _DEFAULT_DB_PATH
        if not self._is_postgres:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> Any:
        if self._is_postgres:
            return _connect_postgres(self.database_url)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _ph(self) -> str:
        return "%s" if self._is_postgres else "?"

    def _init_schema(self) -> None:
        if self._is_postgres:
            conn = self._connect()
            try:
                cur = conn.cursor()
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS dossiers (
                        case_id TEXT PRIMARY KEY,
                        workspace_id TEXT NOT NULL DEFAULT 'default',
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
                cur.execute(
                    """
                    CREATE INDEX IF NOT EXISTS idx_dossiers_workspace_created
                    ON dossiers (workspace_id, created_at DESC)
                    """
                )
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS media_hashes (
                        id SERIAL PRIMARY KEY,
                        workspace_id TEXT NOT NULL DEFAULT 'default',
                        case_id TEXT NOT NULL,
                        filename TEXT NOT NULL,
                        role TEXT NOT NULL,
                        sha256 TEXT NOT NULL,
                        dhash TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                    """
                )
                cur.execute(
                    """
                    CREATE INDEX IF NOT EXISTS idx_media_hashes_workspace
                    ON media_hashes (workspace_id)
                    """
                )
                cur.execute(_PAYMENT_RECEIPTS_DDL)
                # Supabase serves public tables over its API unless row-level security is on
                cur.execute("ALTER TABLE payment_receipts ENABLE ROW LEVEL SECURITY")
                cur.execute("ALTER TABLE dossiers ENABLE ROW LEVEL SECURITY")
                cur.execute("ALTER TABLE media_hashes ENABLE ROW LEVEL SECURITY")
                conn.commit()
            finally:
                conn.close()
            return

        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS dossiers (
                    case_id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL DEFAULT 'default',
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
                    workspace_id TEXT NOT NULL DEFAULT 'default',
                    case_id TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    role TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    dhash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            # Safe forward migration for existing local SQLite databases
            dossier_cols = {
                row["name"] for row in conn.execute("PRAGMA table_info(dossiers)").fetchall()
            }
            if "workspace_id" not in dossier_cols:
                conn.execute(
                    "ALTER TABLE dossiers ADD COLUMN workspace_id TEXT NOT NULL DEFAULT 'default'"
                )
            media_cols = {
                row["name"] for row in conn.execute("PRAGMA table_info(media_hashes)").fetchall()
            }
            if "workspace_id" not in media_cols:
                conn.execute(
                    "ALTER TABLE media_hashes ADD COLUMN workspace_id TEXT NOT NULL DEFAULT 'default'"
                )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_dossiers_workspace_created
                ON dossiers (workspace_id, created_at DESC)
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_media_hashes_workspace
                ON media_hashes (workspace_id)
                """
            )
            conn.execute(_PAYMENT_RECEIPTS_DDL)
            conn.commit()

    def save_case(
        self,
        signed_dossier: dict[str, Any],
        vault_envelope: dict[str, Any] | None = None,
        workspace_id: str = DEFAULT_WORKSPACE_ID,
    ) -> None:
        """Persist a signed dossier and optional ML-KEM-768 vault envelope for a workspace."""
        ws = sanitize_workspace_id(workspace_id)
        sig = signed_dossier.get("signature", {})
        params = (
            signed_dossier["case_id"],
            ws,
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
        )

        if self._is_postgres:
            conn = self._connect()
            try:
                cur = conn.cursor()
                cur.execute(
                    """
                    INSERT INTO dossiers (
                        case_id, workspace_id, workflow, title, verdict, risk_score,
                        payload_sha256, created_at, dossier_json, vault_json
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (case_id) DO UPDATE SET
                        workspace_id = EXCLUDED.workspace_id,
                        workflow = EXCLUDED.workflow,
                        title = EXCLUDED.title,
                        verdict = EXCLUDED.verdict,
                        risk_score = EXCLUDED.risk_score,
                        payload_sha256 = EXCLUDED.payload_sha256,
                        created_at = EXCLUDED.created_at,
                        dossier_json = EXCLUDED.dossier_json,
                        vault_json = EXCLUDED.vault_json
                    """,
                    params,
                )
                conn.commit()
            finally:
                conn.close()
            return

        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO dossiers (
                    case_id, workspace_id, workflow, title, verdict, risk_score,
                    payload_sha256, created_at, dossier_json, vault_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                params,
            )
            conn.commit()

    def get_case(
        self,
        case_id: str,
        workspace_id: str = DEFAULT_WORKSPACE_ID,
    ) -> dict[str, Any] | None:
        """Retrieve stored dossier and optional vault metadata scoped to workspace_id."""
        ws = sanitize_workspace_id(workspace_id)
        p = self._ph()
        sql = f"SELECT dossier_json, vault_json FROM dossiers WHERE case_id = {p} AND workspace_id = {p}"

        if self._is_postgres:
            conn = self._connect()
            try:
                cur = conn.cursor()
                cur.execute(sql, (case_id, ws))
                row = cur.fetchone()
            finally:
                conn.close()
            if not row:
                return None
            return {
                "dossier": json.loads(row[0]),
                "vault_envelope": json.loads(row[1]) if row[1] else None,
            }

        with self._connect() as conn:
            row = conn.execute(sql, (case_id, ws)).fetchone()
        if not row:
            return None
        return {
            "dossier": json.loads(row["dossier_json"]),
            "vault_envelope": json.loads(row["vault_json"])
            if row["vault_json"]
            else None,
        }

    def list_cases(
        self,
        limit: int = 50,
        workspace_id: str = DEFAULT_WORKSPACE_ID,
    ) -> list[dict[str, Any]]:
        """List recent dossiers ordered newest first within a single workspace."""
        ws = sanitize_workspace_id(workspace_id)
        p = self._ph()
        sql = f"""
            SELECT case_id, workflow, title, verdict, risk_score,
                   payload_sha256, created_at, (vault_json IS NOT NULL) AS has_vault
            FROM dossiers
            WHERE workspace_id = {p}
            ORDER BY created_at DESC
            LIMIT {p}
        """

        if self._is_postgres:
            conn = self._connect()
            try:
                cur = conn.cursor()
                cur.execute(sql, (ws, limit))
                rows = cur.fetchall()
            finally:
                conn.close()
            return [
                {
                    "case_id": row[0],
                    "workflow": row[1],
                    "title": row[2],
                    "verdict": row[3],
                    "risk_score": row[4],
                    "payload_sha256": row[5],
                    "created_at": row[6],
                    "has_vault_envelope": bool(row[7]),
                }
                for row in rows
            ]

        with self._connect() as conn:
            rows = conn.execute(sql, (ws, limit)).fetchall()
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
        workspace_id: str = DEFAULT_WORKSPACE_ID,
    ) -> None:
        """Persist SHA-256 and 64-bit dHash fingerprints scoped to workspace_id."""
        if not media_records:
            return
        ws = sanitize_workspace_id(workspace_id)
        p = self._ph()
        sql = f"""
            INSERT INTO media_hashes (workspace_id, case_id, filename, role, sha256, dhash, created_at)
            VALUES ({p}, {p}, {p}, {p}, {p}, {p}, {p})
        """
        rows_to_insert = [
            (
                ws,
                case_id,
                rec["filename"],
                rec.get("role", "other"),
                rec["sha256"],
                rec.get("dhash", ""),
                created_at,
            )
            for rec in media_records
        ]

        if self._is_postgres:
            conn = self._connect()
            try:
                cur = conn.cursor()
                cur.executemany(sql, rows_to_insert)
                conn.commit()
            finally:
                conn.close()
            return

        with self._connect() as conn:
            conn.executemany(sql, rows_to_insert)
            conn.commit()

    def find_duplicate_media(
        self,
        sha256: str,
        dhash: str,
        exclude_case_id: str | None = None,
        max_hamming: int = 6,
        workspace_id: str = DEFAULT_WORKSPACE_ID,
    ) -> list[dict[str, Any]]:
        """Find exact SHA-256 or near-duplicate perceptual dHash matches within workspace_id."""
        ws = sanitize_workspace_id(workspace_id)
        p = self._ph()
        sql = f"SELECT case_id, filename, role, sha256, dhash, created_at FROM media_hashes WHERE workspace_id = {p}"

        if self._is_postgres:
            conn = self._connect()
            try:
                cur = conn.cursor()
                cur.execute(sql, (ws,))
                raw_rows = cur.fetchall()
            finally:
                conn.close()
            rows = [
                {
                    "case_id": r[0],
                    "filename": r[1],
                    "role": r[2],
                    "sha256": r[3],
                    "dhash": r[4],
                    "created_at": r[5],
                }
                for r in raw_rows
            ]
        else:
            with self._connect() as conn:
                rows = [dict(r) for r in conn.execute(sql, (ws,)).fetchall()]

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
            elif is_distinctive_dhash(dhash) and is_distinctive_dhash(row["dhash"]):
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

    def delete_case(
        self,
        case_id: str,
        workspace_id: str = DEFAULT_WORKSPACE_ID,
    ) -> bool:
        """Permanently purge a dossier and its media_hashes within workspace_id."""
        ws = sanitize_workspace_id(workspace_id)
        p = self._ph()
        del_dossiers = f"DELETE FROM dossiers WHERE case_id = {p} AND workspace_id = {p}"
        del_media = f"DELETE FROM media_hashes WHERE case_id = {p} AND workspace_id = {p}"

        if self._is_postgres:
            conn = self._connect()
            try:
                cur = conn.cursor()
                cur.execute(del_dossiers, (case_id, ws))
                deleted = cur.rowcount > 0
                cur.execute(del_media, (case_id, ws))
                conn.commit()
                return deleted
            finally:
                conn.close()

        with self._connect() as conn:
            cur = conn.execute(del_dossiers, (case_id, ws))
            conn.execute(del_media, (case_id, ws))
            conn.commit()
            return cur.rowcount > 0

    def _write(self, sql: str, params: tuple[Any, ...]) -> int:
        """Run one write statement and return the number of affected rows."""
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(sql, params)
            conn.commit()
            return cur.rowcount
        finally:
            conn.close()

    def reserve_payment(self, payment_id: str, workflow: str, created_at: str) -> bool:
        """Atomically claim a payment. Returns False if it was already used."""
        p = self._ph()
        return (
            self._write(
                "INSERT INTO payment_receipts (payment_id, workflow, status, created_at) "
                f"VALUES ({p}, {p}, 'reserved', {p}) ON CONFLICT (payment_id) DO NOTHING",
                (payment_id, workflow, created_at),
            )
            == 1
        )

    def complete_payment(self, payment_id: str, transaction_ref: str) -> None:
        """Mark a reserved payment as settled."""
        p = self._ph()
        self._write(
            f"UPDATE payment_receipts SET status = 'settled', transaction_ref = {p} "
            f"WHERE payment_id = {p}",
            (transaction_ref, payment_id),
        )

    def release_payment(self, payment_id: str) -> None:
        """Free a reserved payment that was definitely not charged."""
        p = self._ph()
        self._write(
            f"DELETE FROM payment_receipts WHERE payment_id = {p} AND status = 'reserved'",
            (payment_id,),
        )
