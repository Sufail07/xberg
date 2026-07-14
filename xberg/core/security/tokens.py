"""Opaque secret-token generation and hashing.

Refresh tokens, email-verification tokens, password-reset tokens and community
invites are all high-entropy opaque strings handed to the client, while only
their **SHA-256 hash** is stored server-side. This means a database leak cannot
be used to mint valid tokens.
"""

from __future__ import annotations

import hashlib
import secrets

# 256 bits of entropy, URL-safe.
_TOKEN_NBYTES = 32


def generate_token() -> str:
    """Return a new cryptographically-random URL-safe token string."""
    return secrets.token_urlsafe(_TOKEN_NBYTES)


def hash_token(token: str) -> str:
    """Return the hex SHA-256 digest of a token, for storage/lookup."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def verify_token(token: str, token_hash: str) -> bool:
    """Constant-time comparison of a token against its stored hash."""
    return secrets.compare_digest(hash_token(token), token_hash)


__all__ = ["generate_token", "hash_token", "verify_token"]
