"""Repository ports for the auth/identity context.

These are the abstract persistence interfaces the application layer depends on.
Concrete SQLAlchemy implementations live in ``infrastructure/repositories``.
Return types use the ORM models directly (the identity aggregate) to avoid a
parallel domain-entity hierarchy that would add mapping cost without benefit at
this layer — a deliberate, pragmatic DDD choice for a data-centric context.
"""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from datetime import datetime

from xberg.modules.auth.infrastructure.models import (
    EmailVerificationToken,
    OAuthAccount,
    PasswordResetToken,
    RefreshToken,
    Role,
    UserSession,
)
from xberg.modules.users.infrastructure.models import User


class UserRepository(ABC):
    """Persistence operations for :class:`User`."""

    @abstractmethod
    async def get_by_id(self, user_id: uuid.UUID) -> User | None: ...

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    async def add(self, user: User) -> User: ...

    @abstractmethod
    async def flush(self) -> None:
        """Flush pending changes so DB-generated values are populated."""


class RoleRepository(ABC):
    """Lookup for RBAC roles."""

    @abstractmethod
    async def get_by_slug(self, slug: str) -> Role | None: ...


class OAuthAccountRepository(ABC):
    """Persistence for external OAuth identity links."""

    @abstractmethod
    async def get(self, provider: str, provider_account_id: str) -> OAuthAccount | None: ...

    @abstractmethod
    async def add(self, account: OAuthAccount) -> OAuthAccount: ...


class SessionRepository(ABC):
    """Persistence for login sessions and their refresh tokens."""

    @abstractmethod
    async def add_session(self, session: UserSession) -> UserSession: ...

    @abstractmethod
    async def get_session(self, session_id: uuid.UUID) -> UserSession | None: ...

    @abstractmethod
    async def add_refresh_token(self, token: RefreshToken) -> RefreshToken: ...

    @abstractmethod
    async def get_refresh_token(self, token_hash: str) -> RefreshToken | None: ...

    @abstractmethod
    async def revoke_session(self, session_id: uuid.UUID, at: datetime) -> None: ...


class VerificationTokenRepository(ABC):
    """Persistence for one-time email-verification tokens."""

    @abstractmethod
    async def add(self, token: EmailVerificationToken) -> EmailVerificationToken: ...

    @abstractmethod
    async def get_by_hash(self, token_hash: str) -> EmailVerificationToken | None: ...


class PasswordResetTokenRepository(ABC):
    """Persistence for one-time password-reset tokens."""

    @abstractmethod
    async def add(self, token: PasswordResetToken) -> PasswordResetToken: ...

    @abstractmethod
    async def get_by_hash(self, token_hash: str) -> PasswordResetToken | None: ...


__all__ = [
    "OAuthAccountRepository",
    "PasswordResetTokenRepository",
    "RoleRepository",
    "SessionRepository",
    "UserRepository",
    "VerificationTokenRepository",
]
