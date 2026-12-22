"""Print a new key set for THEMIS_KEYS_JSON. The key ID goes to stderr.

Run:
    python -m app.pqc.keygen
"""

from __future__ import annotations

import json
import sys

from app.pqc.service import compute_key_id, generate_keys


def main() -> None:
    """Generate one key set. The output is secret: store it, do not commit it."""
    keys = generate_keys()
    print(json.dumps(keys, separators=(",", ":")))
    key_id = compute_key_id(keys["ed25519_public_b64"], keys["ml_dsa_65_public_b64"])
    print(f"Key ID (public, for the frontend): {key_id}", file=sys.stderr)


if __name__ == "__main__":
    main()
