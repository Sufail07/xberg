"""Pydantic request/response schemas for the users API."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    full_name: str | None
    avatar_url: str | None
    timezone: str
    plan_tier: str
    is_verified: bool
    is_active: bool
    created_at: datetime
    roles: list[str]


class UpdateProfileRequest(BaseModel):
    full_name: str | None = Field(default=None, max_length=255)
    avatar_url: str | None = Field(default=None, max_length=1024)
    timezone: str | None = Field(default=None, max_length=64)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_agent: str | None
    ip_address: str | None
    last_seen_at: datetime | None
    created_at: datetime
    expires_at: datetime
    current: bool


class MessageResponse(BaseModel):
    message: str


__all__ = [
    "ChangePasswordRequest",
    "MessageResponse",
    "SessionResponse",
    "UpdateProfileRequest",
    "UserProfileResponse",
]
