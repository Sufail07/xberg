"""Concrete adapters implementing the auth application ports.

* :class:`Argon2PasswordHasher` wraps :mod:`xberg.core.security.passwords`.
* :class:`JwtTokenIssuer` wraps :mod:`xberg.core.security` for access + opaque tokens.
* :class:`GoogleOAuthProvider` implements the Google OAuth2 authorization-code flow.
"""

from __future__ import annotations

import uuid
from urllib.parse import urlencode

import httpx

from xberg.core.config import settings
from xberg.core.security import (
    create_access_token,
    generate_token,
    hash_password,
    hash_token,
    needs_rehash,
    verify_password,
)
from xberg.modules.auth.application.ports import OAuthUserInfo
from xberg.modules.auth.domain.exceptions import OAuthError

_GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
_GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
_GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"


class Argon2PasswordHasher:
    """PasswordHasher port backed by Argon2id."""

    def hash(self, plain: str) -> str:
        return hash_password(plain)

    def verify(self, plain: str, hashed: str) -> bool:
        return verify_password(plain, hashed)

    def needs_rehash(self, hashed: str) -> bool:
        return needs_rehash(hashed)


class JwtTokenIssuer:
    """TokenIssuer port: JWT access tokens + opaque hashed refresh/one-time tokens."""

    def issue_access_token(
        self,
        *,
        subject: uuid.UUID,
        session_id: uuid.UUID,
        plan_tier: str,
        roles: list[str],
        scopes: list[str],
    ) -> str:
        return create_access_token(
            subject=subject,
            session_id=session_id,
            plan_tier=plan_tier,
            roles=roles,
            scopes=scopes,
        )

    def generate_opaque_token(self) -> str:
        return generate_token()

    def hash_opaque_token(self, token: str) -> str:
        return hash_token(token)


class GoogleOAuthProvider:
    """Google OAuth2 provider (authorization-code flow)."""

    name = "google"

    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        self._client = http_client

    def authorization_url(self, state: str) -> str:
        if not settings.GOOGLE_CLIENT_ID:
            raise OAuthError("Google OAuth is not configured.")
        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "offline",
            "prompt": "consent",
        }
        return f"{_GOOGLE_AUTH_URL}?{urlencode(params)}"

    async def exchange_code(self, code: str) -> OAuthUserInfo:
        if not (settings.GOOGLE_CLIENT_ID and settings.GOOGLE_CLIENT_SECRET):
            raise OAuthError("Google OAuth is not configured.")

        owns_client = self._client is None
        client = self._client or httpx.AsyncClient(timeout=15)
        try:
            token_resp = await client.post(
                _GOOGLE_TOKEN_URL,
                data={
                    "code": code,
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "redirect_uri": settings.GOOGLE_REDIRECT_URI,
                    "grant_type": "authorization_code",
                },
            )
            if token_resp.status_code != 200:
                raise OAuthError("Failed to exchange authorization code.")
            access_token = token_resp.json().get("access_token")
            if not access_token:
                raise OAuthError("Google did not return an access token.")

            userinfo_resp = await client.get(
                _GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if userinfo_resp.status_code != 200:
                raise OAuthError("Failed to fetch Google user info.")
            data = userinfo_resp.json()
        finally:
            if owns_client:
                await client.aclose()

        if not data.get("email"):
            raise OAuthError("Google account has no email.")
        return OAuthUserInfo(
            provider=self.name,
            provider_account_id=str(data["sub"]),
            email=data["email"],
            full_name=data.get("name"),
            avatar_url=data.get("picture"),
            email_verified=bool(data.get("email_verified", False)),
        )


__all__ = ["Argon2PasswordHasher", "GoogleOAuthProvider", "JwtTokenIssuer"]
