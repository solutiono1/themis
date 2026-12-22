"""The server and the browser must hash a dossier to the same bytes."""

import json
import random
import struct
import subprocess
from pathlib import Path

import pytest

from app.pqc.canonical import canonicalize_payload

FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "src" / "lib" / "canonicalJson.ts"
WS = {"X-Themis-Workspace": "ws_canonical_test_workspace"}
SHIPMENT = {
    "supplier_name": "Acme", "origin_country": "DE", "origin_port": "Hamburg",
    "destination_port": "Newark", "shipment_date": "2026-12-15", "declared_value_usd": 0.00001,
}


def _browser(payload: dict) -> bytes:
    script = (
        f"import {{ canonicalJson }} from {json.dumps(FRONTEND.as_uri())};"
        "let raw = ''; for await (const c of process.stdin) raw += c;"
        "process.stdout.write(canonicalJson(JSON.parse(raw)));"
    )
    proc = subprocess.run(
        ["node", "--experimental-strip-types", "--input-type=module", "-e", script],
        input=json.dumps(payload).encode(),
        capture_output=True,
        timeout=30,
    )
    if b"bad option" in proc.stderr:
        pytest.skip("this Node.js version cannot run TypeScript")
    assert proc.returncode == 0, proc.stderr.decode()
    return proc.stdout


@pytest.mark.parametrize(
    ("number", "expected"),
    [  # From RFC 8785 appendix B
        (0.0, "0"), (-0.0, "0"), (5e-324, "5e-324"), (-1.7976931348623157e308, "-1.7976931348623157e+308"),
        (9007199254740992, "9007199254740992"), (295147905179352830000.0, "295147905179352830000"),
        (9.999999999999997e22, "9.999999999999997e+22"), (1e23, "1e+23"), (1e21, "1e+21"),
        (999999999999999900000.0, "999999999999999900000"), (333333333.3333332, "333333333.3333332"),
        (0.000001, "0.000001"), (1e-7, "1e-7"), (0.00001, "0.00001"), (1e16, "10000000000000000"),
        (100.0, "100"), (64800.5, "64800.5"),
    ],
)
def test_numbers_follow_rfc_8785(number, expected) -> None:
    assert canonicalize_payload({"n": number}) == f'{{"n":{expected}}}'.encode()


def test_python_and_browser_agree() -> None:
    rng = random.Random(8785)
    doubles = [struct.unpack("d", rng.randbytes(8))[0] for _ in range(20000)]
    payload = {
        "doubles": [d for d in doubles if d == d and abs(d) != float("inf")],
        "money": [round(rng.uniform(0, 1e7), 2) for _ in range(5000)],
        "tiny": [rng.random() * 10.0 ** -rng.randint(0, 12) for _ in range(5000)],
        "integers": [2**53, 2**53 + 1, 10**20, 10**21, 10**25, -(2**60), True, None],
        "keys": {"10": 1, "9": 2, "b": 3, "a": 4, "\ue000": 5, "\U0001f600": 6, "__proto__": 7, "": 8},
        "text": "é \u2028 \x00 \x1f \x7f \" \\ / \b\f\n\r\t \U0001f600",
    }
    assert canonicalize_payload(payload) == _browser(payload)


def test_ordinary_dossiers_keep_their_old_hash() -> None:
    body = {"b": [1.0, 2.5, "é"], "a": {"x": None, "exposure_usd": 64800.0, "ok": True}}
    old = json.dumps(
        {"a": {"exposure_usd": 64800, "ok": True, "x": None}, "b": [1, 2.5, "é"]},
        separators=(",", ":"), ensure_ascii=False,
    )
    assert canonicalize_payload(body) == old.encode()


def test_small_amounts_verify_in_both_places(api) -> None:
    dossier = api.client.post("/api/v1/audit/shipment", json=SHIPMENT, headers=WS).json()["dossier"]
    assert api.pqc.verify_dossier(dossier)["valid"] is True
    body = {k: v for k, v in dossier.items() if k != "signature"}
    assert canonicalize_payload(dossier) == _browser(body)


@pytest.mark.parametrize("value", ["1e999", "NaN", "Infinity", "1e13"])
def test_unusable_amounts_are_refused(api, value) -> None:
    raw = json.dumps(SHIPMENT).replace("1e-05", value)
    resp = api.client.post(
        "/api/v1/audit/shipment", content=raw, headers={**WS, "Content-Type": "application/json"}
    )
    assert resp.status_code == 422


@pytest.mark.parametrize("value", ["NaN", "1e999", '"\\ud800"'])
def test_verifying_unrepresentable_values_fails_cleanly(api, value) -> None:
    raw = f'{{"dossier": {{"x": {value}, "signature": {{}}}}}}'
    resp = api.client.post(
        "/api/v1/verify", content=raw, headers={"Content-Type": "application/json"}
    )
    assert resp.status_code in {200, 422}
    assert resp.status_code == 422 or resp.json()["valid"] is False
