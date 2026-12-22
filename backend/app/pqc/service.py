"""Hybrid Post-Quantum Cryptography service (Ed25519 + ML-DSA-65 & ML-KEM-768 + AES-256-GCM)."""

from __future__ import annotations

import base64
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

from app.config import settings
from app.pqc.canonical import canonicalize_payload, sha256_hex

_BRIDGE_PATH = Path(__file__).resolve().parent / "pqc_bridge.mjs"
_DEFAULT_KEY_FILE = Path(__file__).resolve().parents[2] / ".themis_keys.json"


def _b64_encode(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _b64_decode(text: str) -> bytes:
    return base64.b64decode(text.encode("ascii"))


def compute_key_id(ed25519_pub_b64: str, ml_dsa_65_pub_b64: str) -> str:
    """Return the SHA-256 fingerprint of a hybrid public key pair."""
    return sha256_hex(_b64_decode(ed25519_pub_b64) + _b64_decode(ml_dsa_65_pub_b64))


def _call_pqc_bridge(payload: dict[str, Any]) -> dict[str, Any]:
    """Execute pure-JS @noble/post-quantum operation via Node stdin/stdout."""
    proc = subprocess.run(
        ["node", str(_BRIDGE_PATH)],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
    )
    return json.loads(proc.stdout)


def generate_keys() -> dict[str, str]:
    """Create a new set of signing and vault keys."""
    ed_priv = Ed25519PrivateKey.generate()
    ed_priv_bytes = ed_priv.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    ed_pub_bytes = ed_priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    mldsa = _call_pqc_bridge({"op": "keygen_mldsa"})
    mlkem = _call_pqc_bridge({"op": "keygen_mlkem"})

    return {
        "ed25519_private_b64": _b64_encode(ed_priv_bytes),
        "ed25519_public_b64": _b64_encode(ed_pub_bytes),
        "ml_dsa_65_secret_b64": mldsa["secretKey"],
        "ml_dsa_65_public_b64": mldsa["publicKey"],
        "ml_kem_768_secret_b64": mlkem["secretKey"],
        "ml_kem_768_public_b64": mlkem["publicKey"],
    }


def parse_keys(raw: str) -> dict[str, str]:
    """Load a key set and check that it is complete and that each pair matches."""
    try:
        keys = json.loads(raw)
        ed_priv = Ed25519PrivateKey.from_private_bytes(_b64_decode(keys["ed25519_private_b64"]))
        ed_pub = ed_priv.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        check = _call_pqc_bridge(
            {
                "op": "check_keys",
                "mldsaSecretB64": keys["ml_dsa_65_secret_b64"],
                "mldsaPublicB64": keys["ml_dsa_65_public_b64"],
                "mlkemSecretB64": keys["ml_kem_768_secret_b64"],
                "mlkemPublicB64": keys["ml_kem_768_public_b64"],
            }
        )
        matches = check["valid"] and _b64_encode(ed_pub) == keys["ed25519_public_b64"]
    except (KeyError, TypeError, ValueError, subprocess.SubprocessError):
        # Not chained: the original error can contain key material.
        raise RuntimeError("The Themis key set is malformed or incomplete") from None
    if not matches:
        raise RuntimeError("The Themis key set has a public key that does not match its private key")
    return keys


class PQCService:
    """Provides hybrid classical + NIST post-quantum dossier sealing and vault encryption."""

    def __init__(self, key_file: Path | None = None) -> None:
        self._explicit_key_file = key_file is not None
        self.key_file = key_file or Path(settings.themis_key_file or _DEFAULT_KEY_FILE)
        self._keys = self._load_or_create_keys()

    def _load_or_create_keys(self) -> dict[str, str]:
        configured = settings.themis_keys_json.get_secret_value().strip()
        if configured and not self._explicit_key_file:
            return parse_keys(configured)
        if self.key_file.exists():
            return parse_keys(self.key_file.read_text(encoding="utf-8"))

        # New keys on a server would orphan every earlier seal and vault, so refuse to start.
        if settings.is_deployed:
            raise RuntimeError(
                "No signing keys found. Set THEMIS_KEYS_JSON (create it with "
                "`python -m app.pqc.keygen`) or point THEMIS_KEY_FILE at a persistent volume."
            )

        keys = generate_keys()
        self.key_file.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.key_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(keys, handle, indent=2)
        return keys

    @property
    def public_bundle(self) -> dict[str, str]:
        """Return public verification and encapsulation keys safe for sharing."""
        return {
            "ed25519_public_b64": self._keys["ed25519_public_b64"],
            "ml_dsa_65_public_b64": self._keys["ml_dsa_65_public_b64"],
            "ml_kem_768_public_b64": self._keys["ml_kem_768_public_b64"],
        }

    @property
    def key_id(self) -> str:
        """Fingerprint of this server's signing key pair."""
        return compute_key_id(
            self._keys["ed25519_public_b64"], self._keys["ml_dsa_65_public_b64"]
        )

    def _trusted_key_ids(self) -> set[str]:
        retired = settings.themis_trusted_key_ids.split(",")
        return {self.key_id, *(k.strip().lower() for k in retired if k.strip())}

    def sign_dossier(self, dossier: dict[str, Any]) -> dict[str, Any]:
        """Compute canonical SHA-256 and attach hybrid Ed25519 + ML-DSA-65 signature."""
        canonical_bytes = canonicalize_payload(dossier)
        digest_hex = sha256_hex(canonical_bytes)
        digest_bytes = digest_hex.encode("ascii")

        ed_priv = Ed25519PrivateKey.from_private_bytes(
            _b64_decode(self._keys["ed25519_private_b64"])
        )
        ed_sig = ed_priv.sign(digest_bytes)

        mldsa_res = _call_pqc_bridge(
            {
                "op": "sign_mldsa",
                "messageB64": _b64_encode(digest_bytes),
                "secretKeyB64": self._keys["ml_dsa_65_secret_b64"],
            }
        )

        signed = {k: v for k, v in dossier.items() if k != "signature"}
        signed["signature"] = {
            "algorithm": "Ed25519+ML-DSA-65",
            "nist_standard": "FIPS-204",
            "key_id": self.key_id,
            "payload_sha256": digest_hex,
            "ed25519_sig_b64": _b64_encode(ed_sig),
            "ed25519_pub_b64": self._keys["ed25519_public_b64"],
            "ml_dsa_65_sig_b64": mldsa_res["signature"],
            "ml_dsa_65_pub_b64": self._keys["ml_dsa_65_public_b64"],
            "signed_at": datetime.now(timezone.utc).isoformat(),
        }
        return signed

    def verify_dossier(self, signed_dossier: dict[str, Any]) -> dict[str, Any]:
        """Independently verify SHA-256 digest, Ed25519 signature, and ML-DSA-65 signature."""
        errors: list[str] = []
        sig_block = signed_dossier.get("signature")
        if not isinstance(sig_block, dict):
            return {
                "valid": False,
                "sha256_match": False,
                "ed25519_valid": False,
                "ml_dsa_65_valid": False,
                "key_trusted": False,
                "errors": ["Missing signature block"],
            }

        try:
            canonical_bytes = canonicalize_payload(signed_dossier)
        except (ValueError, RecursionError):
            return {
                "valid": False,
                "sha256_match": False,
                "ed25519_valid": False,
                "ml_dsa_65_valid": False,
                "key_trusted": False,
                "errors": ["Dossier contains values that JSON cannot represent"],
            }
        computed_sha256 = sha256_hex(canonical_bytes)
        claimed_sha256 = str(sig_block.get("payload_sha256", ""))
        sha256_match = computed_sha256 == claimed_sha256
        if not sha256_match:
            errors.append("Canonical SHA-256 mismatch (payload modified)")

        digest_bytes = computed_sha256.encode("ascii")

        ed_valid = False
        try:
            ed_pub = Ed25519PublicKey.from_public_bytes(
                _b64_decode(str(sig_block["ed25519_pub_b64"]))
            )
            ed_pub.verify(_b64_decode(str(sig_block["ed25519_sig_b64"])), digest_bytes)
            ed_valid = True
        except (InvalidSignature, KeyError, ValueError) as exc:
            errors.append(f"Ed25519 verification failed: {exc}")

        mldsa_valid = False
        try:
            res = _call_pqc_bridge(
                {
                    "op": "verify_mldsa",
                    "messageB64": _b64_encode(digest_bytes),
                    "signatureB64": sig_block["ml_dsa_65_sig_b64"],
                    "publicKeyB64": sig_block["ml_dsa_65_pub_b64"],
                }
            )
            mldsa_valid = bool(res.get("valid"))
            if not mldsa_valid:
                errors.append("ML-DSA-65 signature invalid")
        except (KeyError, ValueError, subprocess.SubprocessError) as exc:
            errors.append(f"ML-DSA-65 verification error: {exc}")

        # A valid signature only proves that *someone* signed this. Anyone can re-sign an
        # edited dossier with their own keys, so the signer must also be one we trust.
        key_id: str | None = None
        try:
            key_id = compute_key_id(
                str(sig_block["ed25519_pub_b64"]), str(sig_block["ml_dsa_65_pub_b64"])
            )
        except (KeyError, ValueError):
            pass
        key_trusted = key_id in self._trusted_key_ids()
        if not key_trusted:
            errors.append("Signed by an unknown key (not a trusted Themis signing key)")

        return {
            "valid": sha256_match and ed_valid and mldsa_valid and key_trusted,
            "key_trusted": key_trusted,
            "key_id": key_id,
            "sha256_match": sha256_match,
            "ed25519_valid": ed_valid,
            "ml_dsa_65_valid": mldsa_valid,
            "computed_sha256": computed_sha256,
            "errors": errors,
        }

    def seal_vault_payload(
        self, plaintext: bytes, aad: bytes = b"themis-vault-v1"
    ) -> dict[str, str]:
        """Encapsulate payload using NIST ML-KEM-768 + HKDF-SHA256 + AES-256-GCM."""
        kem = _call_pqc_bridge(
            {
                "op": "encapsulate_mlkem",
                "publicKeyB64": self._keys["ml_kem_768_public_b64"],
            }
        )
        shared_secret = _b64_decode(kem["sharedSecret"])
        aes_key = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=b"themis-mlkem768-aes256gcm",
        ).derive(shared_secret)
        nonce = os.urandom(12)
        ciphertext = AESGCM(aes_key).encrypt(nonce, plaintext, aad)
        return {
            "kem_algorithm": "ML-KEM-768",
            "nist_standard": "FIPS-203",
            "aead_algorithm": "AES-256-GCM",
            "kem_ciphertext_b64": kem["cipherText"],
            "nonce_b64": _b64_encode(nonce),
            "ciphertext_b64": _b64_encode(ciphertext),
            "aad_b64": _b64_encode(aad),
        }

    def open_vault_payload(self, envelope: dict[str, str]) -> bytes:
        """Decapsulate ML-KEM-768 key and decrypt AES-256-GCM payload."""
        kem = _call_pqc_bridge(
            {
                "op": "decapsulate_mlkem",
                "cipherTextB64": envelope["kem_ciphertext_b64"],
                "secretKeyB64": self._keys["ml_kem_768_secret_b64"],
            }
        )
        shared_secret = _b64_decode(kem["sharedSecret"])
        aes_key = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=b"themis-mlkem768-aes256gcm",
        ).derive(shared_secret)
        return AESGCM(aes_key).decrypt(
            _b64_decode(envelope["nonce_b64"]),
            _b64_decode(envelope["ciphertext_b64"]),
            _b64_decode(envelope["aad_b64"]),
        )
