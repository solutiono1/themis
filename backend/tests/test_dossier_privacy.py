"""The stored and exported dossier must not contain what the vault is there to protect."""

import json

import pytest

from app.engine.redaction import build_redactor

WS = {"X-Themis-Workspace": "ws_privacy_test_workspace"}
NAME, POLICY = "Jane Roe", "MAR-POL-77312"
IBAN = "DE89 3704 0044 0532 0130 00"
CLAIM = {
    "case_ref": f"{NAME} {POLICY}",
    "claimant_name": NAME,
    "policy_number": POLICY,
    "incident_date": "2026-12-08",
    "incident_location": "Port of Long Beach, CA",
    "claimed_cause": "Water intrusion",
    "claimed_amount_usd": 100,
    "claim_narrative": "SECRET-NARRATIVE",
    "repair_invoice_text": f"SECRET-INVOICE pay {IBAN}",
    "line_items": [
        {
            "description": f"Repair for jane roe, {IBAN}",
            "quantity": 1,
            "unit_price_usd": 100,
            "declared_total_usd": 900,
        }
    ],
    "attachments": [
        {"filename": "photo.png", "mime_type": "image/png", "text_content": "SECRET-NOTE"}
    ],
}


@pytest.mark.parametrize("encrypt_vault", [True, False])
def test_dossier_has_no_private_data(api, encrypt_vault) -> None:
    body = {**CLAIM, "encrypt_vault": encrypt_vault}
    result = api.client.post("/api/v1/audit/claim", json=body, headers=WS).json()
    listing = api.client.get("/api/v1/cases", headers=WS).json()
    visible = (json.dumps(result["dossier"]) + json.dumps(listing)).lower()
    for secret in (NAME, POLICY, IBAN, "SECRET-"):
        assert secret.lower() not in visible
    assert "math mismatch" in visible  # the finding itself is kept
    assert api.pqc.verify_dossier(result["dossier"])["valid"] is True

    if encrypt_vault:
        vault = json.loads(api.pqc.open_vault_payload(result["vault_envelope"]))["raw_context"]
        assert vault["claimant_name"] == NAME
        assert vault["policy_number"] == POLICY
        assert "SECRET-INVOICE" in vault["repair_invoice_text"]
    else:
        assert result["vault_envelope"] is None


def test_redaction_leaves_normal_values_alone() -> None:
    redact = build_redactor(["Al"])
    kept = {"text": "Alternator, $64,800.00, 2026-12-08, MSCU4829101, HS 8507600000", "n": 5}
    assert redact(kept) == kept
    assert redact(["paid by AL."]) == ["paid by [redacted]."]


def test_card_numbers_are_masked_but_ids_and_dates_are_not() -> None:
    redact = build_redactor([])
    assert redact("card 4111 1111 1111 1111 now") == "card [redacted] now"
    assert redact("card 4111-1111-1111-1111") == "card [redacted]"
    assert redact("acct 123456789012") == "acct [redacted]"
    kept = {
        "matched_case_id": "THM-20261222-294043",
        "dhash": "1234567890123456",
        "sha256": "1" * 64,
        "flag": "matches THM-20261222-294043 and THM-20261222-294043123456",
        "dates": "from 2026-12-08 2026-12-09",
    }
    assert redact(kept) == kept
