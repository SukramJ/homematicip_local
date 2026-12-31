"""
Check that openccu-loom's device editor module comes from a release of openccu-loom.

The module runs in the browser of an administrator, with that person's rights
in Home Assistant. A connection to the daemon says who answers, not who wrote
the module, so the release signs it: Ed25519 over a fixed prefix and the
module's SHA-256 (openccu-loom ``internal/editorsign``). The public keys are
part of this integration.
"""

from __future__ import annotations

import base64
import binascii
from typing import Final

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

# What the signed text starts with, so a signature made for something else
# with the same key is not valid here.
_SIGNED_PREFIX: Final = b"openccu-loom-editor-v1\n"

# Public keys by the id the manifest names in ``signature_key_id``: 32 bytes,
# Base64. A new key is added here before the daemon signs with it.
EDITOR_PUBLIC_KEYS: Final[dict[str, str]] = {
    "editor-1": "kMbvxOaZRu1KfgQ1EZY+oTorKx/3BEKb8/uhaxzCvwI=",
}


def is_signed_by_release(*, module_hash: str, signature: str | None, key_id: str | None) -> bool:
    """
    Return whether ``signature`` is a release's signature of the module with this hash.

    ``module_hash`` is the hex SHA-256 of the module, ``signature`` the
    manifest's Base64 text. False for a missing or unreadable signature and
    for a key this integration does not know.
    """
    if not signature or not key_id or (public_key := EDITOR_PUBLIC_KEYS.get(key_id)) is None:
        return False
    try:
        Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key)).verify(
            base64.b64decode(signature, validate=True),
            _SIGNED_PREFIX + module_hash.lower().encode("ascii"),
        )
    except binascii.Error, InvalidSignature, ValueError:
        return False
    return True
