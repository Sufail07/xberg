"""SQLAlchemy implementations of the users repository ports.

``SqlAlchemySessionManager`` operates over the shared auth session ORM models
(``UserSession`` / ``RefreshToken``); ownership is always enforced by filtering
on ``user_id`` so a user can only ever see/revoke their own sessions.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from xberg.modules.auth.infrastructure.models import RefreshToken, Role, UserSession
from xberg.modules.users.domain.repositories import (
    ActiveSession,
    SessionManager,
    UserRepository,
)
from xberg.modules.users.infrastructure.models import User


class SqlAlchemyUserRepository(UserRepository):
    """User profile persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        stmt = (
            select(User)
            .where(User.id == user_id, User.deleted_at.is_(None))
            .options(selectinload(User.roles).selectinload(Role.permissions))
        )
        return await self._session.scalar(stmt)

    async def flush(self) -> None:
        await self._session.flush()


class SqlAlchemySessionManager(SessionManager):
    """Login-session listing/revocation over the shared session models."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_active(self, user_id: uuid.UUID) -> list[ActiveSession]:
        now = datetime.now(UTC)
        stmt = (
            select(UserSession)
            .where(
                UserSession.user_id == user_id,
                UserSession.revoked_at.is_(None),
                UserSession.expires_at > now,
            )
            .order_by(UserSession.last_seen_at.desc().nullslast())
        )
        rows = (await self._session.scalars(stmt)).all()
        return [
            ActiveSession(
                id=s.id,
                user_agent=s.user_agent,
                ip_address=s.ip_address,
                last_seen_at=s.last_seen_at,
                created_at=s.created_at,
                expires_at=s.expires_at,
            )
            for s in rows
        ]

    async def revoke_one(self, user_id: uuid.UUID, session_id: uuid.UUID) -> bool:
        now = datetime.now(UTC)
        result = await self._session.execute(
            update(UserSession)
            .where(
                UserSession.id == session_id,
                UserSession.user_id == user_id,
                UserSession.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        if result.rowcount:
            await self._revoke_refresh_tokens_for_sessions([session_id], now)
            return True
        return False

    async def revoke_all(self, user_id: uuid.UUID) -> None:
        now = datetime.now(UTC)
        await self._session.execute(
            update(UserSession)
            .where(UserSession.user_id == user_id, UserSession.revoked_at.is_(None))
            .values(revoked_at=now)
        )
        await self._session.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=now)
        )

    async def revoke_others(self, user_id: uuid.UUID, keep_session_id: uuid.UUID) -> None:
        now = datetime.now(UTC)
        await self._session.execute(
            update(UserSession)
            .where(
                UserSession.user_id == user_id,
                UserSession.id != keep_session_id,
                UserSession.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        await self._session.execute(
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.session_id != keep_session_id,
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )

    async def _revoke_refresh_tokens_for_sessions(
        self, session_ids: list[uuid.UUID], at: datetime
    ) -> None:
        await self._session.execute(
            update(RefreshToken)
            .where(
                RefreshToken.session_id.in_(session_ids),
                RefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=at)
        )


__all__ = ["SqlAlchemySessionManager", "SqlAlchemyUserRepository"]
