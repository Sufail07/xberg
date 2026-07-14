"""Symmetric encryption for data at rest (broker credentials, API keys).

Wraps Fernet (AES-128-CBC + HMAC) behind a tiny interface so the rest of the
codebase never touches key material directly. The key is read from
:data:`settings.CREDENTIALS_ENCRYPTION_KEY` and must be a 32-byte urlsafe-base64
value (generate with ``cryptography.fernet.Fernet.generate_key()``).
"""

from __future__ import annotations

import base64
import hashlib
import json
from typing import Any

from cryptography.fernet import Fernet, InvalidToken

from xberg.core.config import settings
from xberg.core.exceptions import XbergError


class EncryptionError(XbergError):
    """Raised when encryption or decryption of secret data fails."""

    code = "encryption_error"


def _build_fernet() -> Fernet:
    """Derive a valid Fernet key from the configured secret.

    Accepts either a proper 44-char urlsafe-base64 Fernet key or an arbitrary
    string, which is deterministically hashed to 32 bytes and base64-encoded so
    local/dev setups work without generating a formal key.
    """
    raw = settings.CREDENTIALS_ENCRYPTION_KEY.encode()
    try:
        # Fast path: already a valid Fernet key.
        return Fernet(raw)
    except (ValueError, TypeError):
        digest = hashlib.sha256(raw).digest()
        return Fernet(base64.urlsafe_b64encode(digest))


_fernet = _build_fernet()


def encrypt_str(plaintext: str) -> str:
    """Encrypt a string, returning a urlsafe-base64 token."""
    return _fernet.encrypt(plaintext.encode()).decode()


def decrypt_str(token: str) -> str:
    """Decrypt a token produced by :func:`encrypt_str`."""
    try:
        return _fernet.decrypt(token.encode()).decode()
    except InvalidToken as exc:  # pragma: no cover - defensive
        raise EncryptionError("Failed to decrypt secret value.") from exc


def encrypt_json(data: dict[str, Any]) -> str:
    """Serialise a mapping to JSON and encrypt it."""
    return encrypt_str(json.dumps(data, separators=(",", ":"), sort_keys=True))


def decrypt_json(token: str) -> dict[str, Any]:
    """Decrypt and deserialise a mapping produced by :func:`encrypt_json`."""
    result: dict[str, Any] = json.loads(decrypt_str(token))
    return result


__all__ = [
    "EncryptionError",
    "decrypt_json",
    "decrypt_str",
    "encrypt_json",
    "encrypt_str",
]
