"""Application-layer DTOs for the auth context.

Plain dataclasses used as inputs/outputs of :class:`AuthService`, keeping the
service decoupled from HTTP request/response schemas (which live in the
presentation layer).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field


@dataclass(slots=True)
class RequestContext:
    """Ambient request metadata used for session/audit records."""

    ip_address: str | None = None
    user_agent: str | None = None


@dataclass(slots=True)
class RegisterCommand:
    email: str
    password: str
    full_name: str | None = None


@dataclass(slots=True)
class LoginCommand:
    email: str
    password: str
    context: RequestContext = field(default_factory=RequestContext)


@dataclass(slots=True)
class RefreshCommand:
    refresh_token: str
    context: RequestContext = field(default_factory=RequestContext)


@dataclass(slots=True)
class OAuthLoginCommand:
    code: str
    context: RequestContext = field(default_factory=RequestContext)


@dataclass(slots=True)
class TokenPair:
    """The credentials returned to a client after login/refresh."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 0


@dataclass(slots=True)
class AuthenticatedUser:
    """Lightweight identity projection returned alongside tokens."""

    id: uuid.UUID
    email: str
    full_name: str | None
    plan_tier: str
    is_verified: bool
    roles: list[str]


@dataclass(slots=True)
class RegisterResult:
    user: AuthenticatedUser
    # Verification token is surfaced only in non-production for testing/dev.
    verification_token: str | None = None


__all__ = [
    "AuthenticatedUser",
    "LoginCommand",
    "OAuthLoginCommand",
    "RefreshCommand",
    "RegisterCommand",
    "RegisterResult",
    "RequestContext",
    "TokenPair",
]
