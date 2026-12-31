"""Sign the editor component of a self-built openccu-loom for one e2e run.

The integration loads the device editor only with the signature of a release
(``loom_editor_signature.py``). A daemon built from source has none, so the
workflow signs the component with a key made for this run, before ``go build``
embeds it, and the tests add the public half to the keys the integration knows.
The private half is never written anywhere.

Usage: ``python tests/e2e/sign_editor.py <component directory>``; prints the
public key, which the tests read from ``E2E_EDITOR_PUBLIC_KEY``.
"""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

KEY_ID = "e2e"


def sign(component_dir: Path) -> str:
    """Write ``signature.json`` next to the module; return the public key in Base64."""
    key = Ed25519PrivateKey.generate()
    digest = hashlib.sha256((component_dir / "editor.js").read_bytes()).hexdigest()
    # File name and fields: openccu-loom internal/editorsign/editorsign.go.
    signature = key.sign(f"openccu-loom-editor-v1\n{digest}".encode("ascii"))
    (component_dir / "signature.json").write_text(
        json.dumps({"key_id": KEY_ID, "signature": base64.b64encode(signature).decode()}), encoding="utf-8"
    )
    return base64.b64encode(key.public_key().public_bytes_raw()).decode()


if __name__ == "__main__":
    print(sign(Path(sys.argv[1])))
