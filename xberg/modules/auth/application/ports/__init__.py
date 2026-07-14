"""Application ports for the auth context.

The application layer depends on these abstractions (Protocols) rather than
concrete crypto/HTTP libraries, so adapters can be swapped and unit tests can
supply fakes. Implementations live in ``infrastructure/adapters``.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Protocol


class PasswordHasher(Protocol):
    """Hashes and verifies passwords."""

    def hash(self, plain: str) -> str: ...

    def verify(self, plain: str, hashed: str) -> bool: ...

    def needs_rehash(self, hashed: str) -> bool: ...


class TokenIssuer(Protocol):
    """Issues signed access tokens and opaque refresh/one-time tokens."""

    def issue_access_token(
        self,
        *,
        subject: uuid.UUID,
        session_id: uuid.UUID,
        plan_tier: str,
        roles: list[str],
        scopes: list[str],
    ) -> str: ...

    def generate_opaque_token(self) -> str: ...

    def hash_opaque_token(self, token: str) -> str: ...


@dataclass(slots=True)
class OAuthUserInfo:
    """Normalised identity returned by an OAuth provider."""

    provider: str
    provider_account_id: str
    email: str
    full_name: str | None = None
    avatar_url: str | None = None
    email_verified: bool = False


class OAuthProvider(Protocol):
    """Resolves an authorization code into verified user info."""

    @property
    def name(self) -> str: ...

    def authorization_url(self, state: str) -> str: ...

    async def exchange_code(self, code: str) -> OAuthUserInfo: ...


__all__ = ["OAuthProvider", "OAuthUserInfo", "PasswordHasher", "TokenIssuer"]
