"""Pydantic request/response schemas for the auth API."""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class LogoutRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class VerifyEmailRequest(BaseModel):
    token: str = Field(min_length=1)


class ResendVerificationRequest(BaseModel):
    email: EmailStr


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)


class GoogleAuthorizeUrlResponse(BaseModel):
    """The provider consent URL, for BFF-driven OAuth (no browser redirect)."""

    url: str


class GoogleTokenRequest(BaseModel):
    """Exchange a Google auth code for tokens. CSRF state is validated by the
    caller (the frontend BFF) before this is invoked, so no state is needed."""

    code: str = Field(min_length=1)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    full_name: str | None
    plan_tier: str
    is_verified: bool
    roles: list[str]


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class LoginResponse(BaseModel):
    user: UserResponse
    tokens: TokenResponse


class RegisterResponse(BaseModel):
    user: UserResponse
    # Present only in non-production to ease local/dev testing.
    verification_token: str | None = None


class MessageResponse(BaseModel):
    message: str
    # Dev-only echo of a freshly issued token (never populated in production).
    debug_token: str | None = None


__all__ = [
    "ForgotPasswordRequest",
    "GoogleAuthorizeUrlResponse",
    "GoogleTokenRequest",
    "LoginRequest",
    "LoginResponse",
    "LogoutRequest",
    "MessageResponse",
    "RefreshRequest",
    "RegisterRequest",
    "RegisterResponse",
    "ResendVerificationRequest",
    "ResetPasswordRequest",
    "TokenResponse",
    "UserResponse",
    "VerifyEmailRequest",
]
