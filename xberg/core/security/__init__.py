"""Core security primitives: password hashing, JWT, opaque tokens, encryption."""

from xberg.core.security.encryption import (
    decrypt_json,
    decrypt_str,
    encrypt_json,
    encrypt_str,
)
from xberg.core.security.jwt_utils import (
    TokenPayload,
    create_access_token,
    decode_access_token,
)
from xberg.core.security.passwords import hash_password, needs_rehash, verify_password
from xberg.core.security.tokens import generate_token, hash_token, verify_token

__all__ = [
    "TokenPayload",
    "create_access_token",
    "decode_access_token",
    "decrypt_json",
    "decrypt_str",
    "encrypt_json",
    "encrypt_str",
    "generate_token",
    "hash_password",
    "hash_token",
    "needs_rehash",
    "verify_password",
    "verify_token",
]
