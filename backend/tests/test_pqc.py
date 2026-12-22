"""Tests for hybrid NIST ML-DSA-65 + Ed25519 sealing and ML-KEM-768 vault encryption."""

from pathlib import Path

from app.config import settings
from app.pqc.service import PQCService


def test_dossier_sign_verify_and_tamper_detection(tmp_path: Path) -> None:
    """Valid dossiers verify cleanly; mutating 1 field breaks SHA-256, Ed25519, and ML-DSA-65."""
    svc = PQCService(key_file=tmp_path / "keys.json")
    dossier = {
        "case_id": "THM-TEST-001",
        "workflow": "shipment_audit",
        "risk_score": 82,
        "verdict": "REJECT",
        "findings": ["BitMind detected AI-manipulated inspection photo"],
    }

    signed = svc.sign_dossier(dossier)
    assert signed["signature"]["algorithm"] == "Ed25519+ML-DSA-65"
    assert signed["signature"]["nist_standard"] == "FIPS-204"

    ok = svc.verify_dossier(signed)
    assert ok["valid"] is True
    assert ok["sha256_match"] is True
    assert ok["ed25519_valid"] is True
    assert ok["ml_dsa_65_valid"] is True
    assert ok["errors"] == []

    # Mutate 1 numeric value in payload -> must fail verification
    tampered = dict(signed)
    tampered["risk_score"] = 12
    bad = svc.verify_dossier(tampered)
    assert bad["valid"] is False
    assert bad["sha256_match"] is False


def test_mlkem_vault_seal_and_open_roundtrip(tmp_path: Path) -> None:
    """Sensitive invoice/PII payload round-trips cleanly via ML-KEM-768 + AES-256-GCM."""
    svc = PQCService(key_file=tmp_path / "keys.json")
    secret_invoice = b'{"supplier":"Shenzhen Nova Optics","tax_id":"91440300MA5F","amount_usd":48200}'
    envelope = svc.seal_vault_payload(secret_invoice)
    assert envelope["kem_algorithm"] == "ML-KEM-768"
    assert envelope["nist_standard"] == "FIPS-203"

    decrypted = svc.open_vault_payload(envelope)
    assert decrypted == secret_invoice


def test_dossier_resigned_with_another_key_is_rejected(tmp_path: Path, monkeypatch) -> None:
    """Valid signatures are not enough: the signing key must be one we trust."""
    themis = PQCService(key_file=tmp_path / "themis.json")
    attacker = PQCService(key_file=tmp_path / "attacker.json")
    dossier = themis.sign_dossier({"case_id": "THM-1", "verdict": "REJECT"})
    forged = attacker.sign_dossier({**dossier, "verdict": "APPROVE"})
    forged["signature"]["key_id"] = themis.key_id  # claiming our ID must not help

    result = themis.verify_dossier(forged)
    assert result["ed25519_valid"] and result["ml_dsa_65_valid"] and result["sha256_match"]
    assert result["key_trusted"] is False
    assert result["valid"] is False

    monkeypatch.setattr(settings, "themis_trusted_key_ids", f" {attacker.key_id.upper()} ,")
    assert themis.verify_dossier(forged)["valid"] is True
