"""SQLAlchemy implementations of the auth repository ports.

Each repository wraps the request-scoped :class:`AsyncSession`. They ``add`` and
query but never commit — the unit-of-work boundary is the request (the
``get_session`` dependency commits on success), keeping multi-step use-cases
atomic.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from xberg.modules.auth.domain.repositories import (
    OAuthAccountRepository,
    PasswordResetTokenRepository,
    RoleRepository,
    SessionRepository,
    UserRepository,
    VerificationTokenRepository,
)
from xberg.modules.auth.infrastructure.models import (
    EmailVerificationToken,
    OAuthAccount,
    PasswordResetToken,
    RefreshToken,
    Role,
    UserSession,
)
from xberg.modules.users.infrastructure.models import User


class SqlAlchemyUserRepository(UserRepository):
    """User persistence backed by SQLAlchemy."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        stmt = (
            select(User)
            .where(User.id == user_id, User.deleted_at.is_(None))
            .options(selectinload(User.roles).selectinload(Role.permissions))
        )
        return await self._session.scalar(stmt)

    async def get_by_email(self, email: str) -> User | None:
        stmt = (
            select(User)
            .where(func.lower(User.email) == email.lower(), User.deleted_at.is_(None))
            .options(selectinload(User.roles).selectinload(Role.permissions))
        )
        return await self._session.scalar(stmt)

    async def add(self, user: User) -> User:
        self._session.add(user)
        return user

    async def flush(self) -> None:
        await self._session.flush()


class SqlAlchemyRoleRepository(RoleRepository):
    """Role lookup backed by SQLAlchemy."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_slug(self, slug: str) -> Role | None:
        stmt = (
            select(Role)
            .where(Role.slug == slug, Role.deleted_at.is_(None))
            .options(selectinload(Role.permissions))
        )
        return await self._session.scalar(stmt)


class SqlAlchemyOAuthAccountRepository(OAuthAccountRepository):
    """OAuth account-link persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, provider: str, provider_account_id: str) -> OAuthAccount | None:
        stmt = select(OAuthAccount).where(
            OAuthAccount.provider == provider,
            OAuthAccount.provider_account_id == provider_account_id,
        )
        return await self._session.scalar(stmt)

    async def add(self, account: OAuthAccount) -> OAuthAccount:
        self._session.add(account)
        return account


class SqlAlchemySessionRepository(SessionRepository):
    """Login-session and refresh-token persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_session(self, session: UserSession) -> UserSession:
        self._session.add(session)
        return session

    async def get_session(self, session_id: uuid.UUID) -> UserSession | None:
        return await self._session.get(UserSession, session_id)

    async def add_refresh_token(self, token: RefreshToken) -> RefreshToken:
        self._session.add(token)
        return token

    async def get_refresh_token(self, token_hash: str) -> RefreshToken | None:
        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        return await self._session.scalar(stmt)

    async def revoke_session(self, session_id: uuid.UUID, at: datetime) -> None:
        # Revoke the session and all its refresh tokens.
        await self._session.execute(
            update(UserSession)
            .where(UserSession.id == session_id, UserSession.revoked_at.is_(None))
            .values(revoked_at=at)
        )
        await self._session.execute(
            update(RefreshToken)
            .where(RefreshToken.session_id == session_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=at)
        )


class SqlAlchemyVerificationTokenRepository(VerificationTokenRepository):
    """Email-verification token persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, token: EmailVerificationToken) -> EmailVerificationToken:
        self._session.add(token)
        return token

    async def get_by_hash(self, token_hash: str) -> EmailVerificationToken | None:
        stmt = select(EmailVerificationToken).where(
            EmailVerificationToken.token_hash == token_hash
        )
        return await self._session.scalar(stmt)


class SqlAlchemyPasswordResetTokenRepository(PasswordResetTokenRepository):
    """Password-reset token persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, token: PasswordResetToken) -> PasswordResetToken:
        self._session.add(token)
        return token

    async def get_by_hash(self, token_hash: str) -> PasswordResetToken | None:
        stmt = select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash)
        return await self._session.scalar(stmt)


__all__ = [
    "SqlAlchemyOAuthAccountRepository",
    "SqlAlchemyPasswordResetTokenRepository",
    "SqlAlchemyRoleRepository",
    "SqlAlchemySessionRepository",
    "SqlAlchemyUserRepository",
    "SqlAlchemyVerificationTokenRepository",
]
