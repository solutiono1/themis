"""Signing keys must survive a redeploy, and a server must not invent new ones."""

import json
from pathlib import Path

import pytest
from pydantic import SecretStr

from app.config import settings
from app.pqc import service
from app.pqc.service import PQCService, generate_keys


@pytest.fixture
def fresh_disk(tmp_path: Path, monkeypatch):
    """Start with no key file, as in a new container."""
    monkeypatch.setattr(service, "_DEFAULT_KEY_FILE", tmp_path / "keys.json")
    monkeypatch.setattr(settings, "themis_key_file", "")
    monkeypatch.setattr(settings, "themis_keys_json", SecretStr(""))
    return tmp_path


@pytest.mark.parametrize(
    ("name", "value"), [("themis_env", "production"), ("railway_environment_id", "abc")]
)
def test_hosted_server_refuses_to_invent_keys(fresh_disk, monkeypatch, name, value) -> None:
    monkeypatch.setattr(settings, name, value)
    with pytest.raises(RuntimeError, match="No signing keys"):
        PQCService()
    assert list(fresh_disk.iterdir()) == []


def test_configured_keys_survive_a_redeploy(fresh_disk, monkeypatch) -> None:
    monkeypatch.setattr(settings, "themis_env", "production")
    monkeypatch.setattr(settings, "themis_keys_json", SecretStr(json.dumps(generate_keys())))
    before = PQCService()
    dossier = before.sign_dossier({"case_id": "THM-1"})
    vault = before.seal_vault_payload(b"invoice")

    after = PQCService()
    assert after.verify_dossier(dossier)["valid"] is True
    assert after.open_vault_payload(vault) == b"invoice"
    assert list(fresh_disk.iterdir()) == []


def test_local_key_file_is_private_and_reused(fresh_disk) -> None:
    first = PQCService()
    assert first.key_file.stat().st_mode & 0o077 == 0
    assert PQCService().key_id == first.key_id


def test_bad_key_sets_are_refused_without_leaking_them(fresh_disk, monkeypatch) -> None:
    ours, other = generate_keys(), generate_keys()
    mixed = [
        {**ours, name: other[name]}
        for name in ("ed25519_public_b64", "ml_dsa_65_public_b64", "ml_kem_768_public_b64")
    ]
    for bad in ("not json", "{}", *map(json.dumps, mixed)):
        monkeypatch.setattr(settings, "themis_keys_json", SecretStr(bad))
        with pytest.raises(RuntimeError) as err:
            PQCService()
        assert ours["ed25519_private_b64"] not in str(err.value)
        assert err.value.__suppress_context__ or err.value.__context__ is None
