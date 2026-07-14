"""FastAPI dependency wiring (composition root) for the auth context.

Builds an :class:`AuthService` from the request-scoped session and concrete
adapters, and provides the authentication/authorization dependencies used across
the whole API:

* :func:`get_current_user` — decode the bearer token and load the user.
* :func:`get_current_active_user` — additionally require an active account.
* :func:`require_verified` — require a verified email.
* :func:`require_permissions` / :func:`require_roles` — RBAC guards.

Access-token claims carry roles + scopes, so most guards need no DB hit.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.core.database import get_session
from xberg.core.email import get_email_sender
from xberg.core.exceptions import AuthenticationError, PermissionDeniedError
from xberg.core.security import TokenPayload, decode_access_token
from xberg.modules.auth.application.services import AuthService
from xberg.modules.auth.infrastructure.adapters import (
    Argon2PasswordHasher,
    GoogleOAuthProvider,
    JwtTokenIssuer,
)
from xberg.modules.auth.infrastructure.repositories import (
    SqlAlchemyOAuthAccountRepository,
    SqlAlchemyPasswordResetTokenRepository,
    SqlAlchemyRoleRepository,
    SqlAlchemySessionRepository,
    SqlAlchemyUserRepository,
    SqlAlchemyVerificationTokenRepository,
)
from xberg.modules.users.infrastructure.models import User

# auto_error=False so we can raise our own structured 401.
_bearer = HTTPBearer(auto_error=False)

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_auth_service(session: SessionDep) -> AuthService:
    """Construct the AuthService with all adapters wired to this request's session."""
    return AuthService(
        users=SqlAlchemyUserRepository(session),
        roles=SqlAlchemyRoleRepository(session),
        oauth_accounts=SqlAlchemyOAuthAccountRepository(session),
        sessions=SqlAlchemySessionRepository(session),
        verification_tokens=SqlAlchemyVerificationTokenRepository(session),
        reset_tokens=SqlAlchemyPasswordResetTokenRepository(session),
        hasher=Argon2PasswordHasher(),
        tokens=JwtTokenIssuer(),
        email_sender=get_email_sender(),
        oauth_provider=GoogleOAuthProvider(),
    )


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


def get_token_payload(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> TokenPayload:
    """Decode and validate the bearer access token, returning its claims."""
    if credentials is None or not credentials.credentials:
        raise AuthenticationError("Missing bearer token.", code="missing_token")
    return decode_access_token(credentials.credentials)


TokenPayloadDep = Annotated[TokenPayload, Depends(get_token_payload)]


async def get_current_user(payload: TokenPayloadDep, session: SessionDep) -> User:
    """Load the authenticated user (with roles/permissions) from the token subject."""
    repo = SqlAlchemyUserRepository(session)
    user = await repo.get_by_id(payload.user_id)
    if user is None:
        raise AuthenticationError("User not found.", code="user_not_found")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_current_active_user(user: CurrentUser) -> User:
    """Require the authenticated user to have an active account."""
    if not user.is_active:
        raise AuthenticationError("Account is inactive.", code="account_inactive")
    return user


ActiveUser = Annotated[User, Depends(get_current_active_user)]


async def require_verified(user: ActiveUser) -> User:
    """Require the authenticated user to have a verified email."""
    if not user.is_verified:
        raise PermissionDeniedError("Email verification required.", code="email_not_verified")
    return user


VerifiedUser = Annotated[User, Depends(require_verified)]


def require_permissions(*required: str) -> Callable[..., Awaitable[User]]:
    """Return a dependency that requires all given permission scopes.

    Superusers and holders of the ``*:*`` wildcard bypass the check. Scopes are
    read from the token claims (no DB hit).
    """

    async def _guard(payload: TokenPayloadDep, user: ActiveUser) -> User:
        scopes = set(payload.scopes)
        if user.is_superuser or "*:*" in scopes:
            return user
        missing = [perm for perm in required if perm not in scopes]
        if missing:
            raise PermissionDeniedError(
                "Insufficient permissions.",
                details={"missing": missing},
            )
        return user

    return _guard


def require_roles(*required: str) -> Callable[..., Awaitable[User]]:
    """Return a dependency that requires at least one of the given roles."""

    async def _guard(payload: TokenPayloadDep, user: ActiveUser) -> User:
        if user.is_superuser:
            return user
        if not set(required) & set(payload.roles):
            raise PermissionDeniedError(
                "Insufficient role.",
                details={"required_any": list(required)},
            )
        return user

    return _guard


def client_context(request: Request) -> tuple[str | None, str | None]:
    """Extract (ip_address, user_agent) from the request for session records."""
    ip = request.client.host if request.client else None
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        ip = forwarded.split(",")[0].strip()
    return ip, request.headers.get("user-agent")


__all__ = [
    "ActiveUser",
    "AuthServiceDep",
    "CurrentUser",
    "TokenPayloadDep",
    "VerifiedUser",
    "client_context",
    "get_auth_service",
    "get_current_active_user",
    "get_current_user",
    "get_token_payload",
    "require_permissions",
    "require_roles",
    "require_verified",
]
