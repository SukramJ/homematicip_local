"""Tests for the signature of openccu-loom's device editor module."""

from __future__ import annotations

import base64
import hashlib

import pytest

from custom_components.homematicip_local import loom_editor_signature
from custom_components.homematicip_local.loom_editor_signature import is_signed_by_release

# Test vector of openccu-loom ``internal/editorsign``; the key signs nothing else.
_KEY_ID = "test"
_PUBLIC_KEY = "iojj3XQJ8ZX9UtstPLpdcspnCb8dlBIb83SIAbQPb1w="
_HASH = hashlib.sha256(b"export const editor = 1;\n").hexdigest()
_SIGNATURE = "2R7IRAqfLDbu4zyJPtt6jhXSqxojPArKqUPXcwB6rk/asdidR8Uo7KGlifi5GzB8OMNOtBEBkwCQrIjvqfwOCQ=="


@pytest.fixture(autouse=True)
def _known_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(loom_editor_signature.EDITOR_PUBLIC_KEYS, _KEY_ID, _PUBLIC_KEY)


def test_a_release_signature_is_accepted() -> None:
    """The daemon's test vector verifies, whatever the case of the hash."""
    assert is_signed_by_release(module_hash=_HASH, signature=_SIGNATURE, key_id=_KEY_ID)
    assert is_signed_by_release(module_hash=_HASH.upper(), signature=_SIGNATURE, key_id=_KEY_ID)


@pytest.mark.parametrize(
    ("module_hash", "signature", "key_id"),
    [
        (hashlib.sha256(b"other").hexdigest(), _SIGNATURE, _KEY_ID),
        (_HASH, base64.b64encode(bytes(64)).decode(), _KEY_ID),
        (_HASH, _SIGNATURE, "editor-1"),
        (_HASH, _SIGNATURE, "unknown"),
        (_HASH, _SIGNATURE, None),
        (_HASH, None, _KEY_ID),
        (_HASH, "", _KEY_ID),
        (_HASH, "not base64!", _KEY_ID),
        (_HASH, base64.b64encode(b"short").decode(), _KEY_ID),
    ],
)
def test_anything_else_is_refused(module_hash: str, signature: str | None, key_id: str | None) -> None:
    """Another module, another key and a missing or unreadable signature are refused, without an error."""
    assert not is_signed_by_release(module_hash=module_hash, signature=signature, key_id=key_id)


def test_the_release_keys_can_be_read() -> None:
    """Every built-in key is a 32-byte Ed25519 public key."""
    for public_key in loom_editor_signature.EDITOR_PUBLIC_KEYS.values():
        assert len(base64.b64decode(public_key, validate=True)) == 32
