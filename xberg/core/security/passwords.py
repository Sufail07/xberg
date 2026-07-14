"""Password hashing using Argon2id (with a bcrypt fallback verifier).

Argon2id is the current OWASP-recommended password KDF. We expose a tiny module
API so the rest of the app never imports passlib directly. bcrypt is kept as a
deprecated scheme so legacy hashes still verify and are transparently upgraded.
"""

from __future__ import annotations

from passlib.context import CryptContext

_pwd_context = CryptContext(
    schemes=["argon2", "bcrypt"],
    deprecated=["bcrypt"],
    argon2__time_cost=3,
    argon2__memory_cost=65536,
    argon2__parallelism=4,
)


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password for storage."""
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored hash (constant-time)."""
    return _pwd_context.verify(plain_password, password_hash)


def needs_rehash(password_hash: str) -> bool:
    """Return True if the hash uses a deprecated scheme/params and should be upgraded."""
    return _pwd_context.needs_update(password_hash)


__all__ = ["hash_password", "needs_rehash", "verify_password"]
