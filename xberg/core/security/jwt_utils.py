"""JWT access-token encoding and decoding (PyJWT).

Access tokens are short-lived, signed with HS256 and carry the user id (``sub``),
plan tier, roles and scopes so most authorization checks need no database hit.
Refresh is handled separately via opaque, rotated, hashed tokens (see
``tokens`` and the auth module) rather than long-lived JWTs.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt

from xberg.core.config import settings
from xberg.core.exceptions import AuthenticationError

_ALGORITHM = settings.JWT_ALGORITHM


class TokenPayload:
    """Decoded, validated access-token claims."""

    def __init__(self, raw: dict[str, Any]) -> None:
        self.raw = raw
        self.subject: str = raw["sub"]
        self.session_id: str | None = raw.get("sid")
        self.plan_tier: str | None = raw.get("plan")
        self.roles: list[str] = raw.get("roles", [])
        self.scopes: list[str] = raw.get("scopes", [])
        self.token_type: str = raw.get("type", "access")

    @property
    def user_id(self) -> uuid.UUID:
        return uuid.UUID(self.subject)


def create_access_token(
    *,
    subject: str | uuid.UUID,
    session_id: str | uuid.UUID | None = None,
    plan_tier: str | None = None,
    roles: list[str] | None = None,
    scopes: list[str] | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    """Create a signed access token for the given subject."""
    now = datetime.now(UTC)
    expire = now + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload: dict[str, Any] = {
        "sub": str(subject),
        "type": "access",
        "iat": int(now.timestamp()),
        "nbf": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "jti": secrets_jti(),
    }
    if session_id is not None:
        payload["sid"] = str(session_id)
    if plan_tier is not None:
        payload["plan"] = plan_tier
    if roles is not None:
        payload["roles"] = roles
    if scopes is not None:
        payload["scopes"] = scopes
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=_ALGORITHM)


def decode_access_token(token: str) -> TokenPayload:
    """Decode and validate an access token, raising on any failure."""
    try:
        raw = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[_ALGORITHM],
            options={"require": ["exp", "sub", "iat"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise AuthenticationError("Access token has expired.", code="token_expired") from exc
    except jwt.PyJWTError as exc:
        raise AuthenticationError("Invalid access token.", code="token_invalid") from exc

    payload = TokenPayload(raw)
    if payload.token_type != "access":
        raise AuthenticationError("Wrong token type.", code="token_invalid")
    return payload


def secrets_jti() -> str:
    """Return a unique token id (jti) for replay/blacklist tracking."""
    import secrets

    return secrets.token_urlsafe(12)


__all__ = ["TokenPayload", "create_access_token", "decode_access_token"]
