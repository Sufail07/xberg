"""Users API router (v1).

Self-service endpoints for the authenticated user: profile read/update, password
change, account deactivation, and login-session management. All routes require a
valid access token (reusing auth's ``CurrentUser`` dependency); the token's
session id (``sid``) is used to distinguish the current session.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, status

from xberg.modules.auth.presentation.v1.dependencies import ActiveUser, TokenPayloadDep
from xberg.modules.users.application.dto import (
    ChangePasswordCommand,
    UpdateProfileCommand,
)
from xberg.modules.users.presentation.v1.dependencies import UserServiceDep
from xberg.modules.users.presentation.v1.schemas import (
    ChangePasswordRequest,
    MessageResponse,
    SessionResponse,
    UpdateProfileRequest,
    UserProfileResponse,
)

router = APIRouter()


def _session_id(payload: TokenPayloadDep) -> uuid.UUID | None:
    return uuid.UUID(payload.session_id) if payload.session_id else None


@router.get("/me", response_model=UserProfileResponse, summary="Get my profile")
async def get_me(user: ActiveUser, service: UserServiceDep) -> UserProfileResponse:
    profile = await service.get_profile(user.id)
    return UserProfileResponse.model_validate(profile)


@router.patch("/me", response_model=UserProfileResponse, summary="Update my profile")
async def update_me(
    body: UpdateProfileRequest, user: ActiveUser, service: UserServiceDep
) -> UserProfileResponse:
    profile = await service.update_profile(
        user.id,
        UpdateProfileCommand(
            full_name=body.full_name, avatar_url=body.avatar_url, timezone=body.timezone
        ),
    )
    return UserProfileResponse.model_validate(profile)


@router.post(
    "/me/change-password",
    response_model=MessageResponse,
    summary="Change my password (revokes other sessions)",
)
async def change_password(
    body: ChangePasswordRequest,
    user: ActiveUser,
    service: UserServiceDep,
    payload: TokenPayloadDep,
) -> MessageResponse:
    sid = _session_id(payload) or uuid.uuid4()
    await service.change_password(
        user.id,
        ChangePasswordCommand(
            current_password=body.current_password, new_password=body.new_password
        ),
        current_session_id=sid,
    )
    return MessageResponse(message="Password changed. Other sessions were signed out.")


@router.delete(
    "/me",
    response_model=MessageResponse,
    summary="Deactivate my account",
)
async def deactivate_me(user: ActiveUser, service: UserServiceDep) -> MessageResponse:
    await service.deactivate_account(user.id)
    return MessageResponse(message="Account deactivated.")


@router.get(
    "/me/sessions",
    response_model=list[SessionResponse],
    summary="List my active sessions",
)
async def list_sessions(
    user: ActiveUser, service: UserServiceDep, payload: TokenPayloadDep
) -> list[SessionResponse]:
    sessions = await service.list_sessions(user.id, current_session_id=_session_id(payload))
    return [SessionResponse.model_validate(s) for s in sessions]


@router.delete(
    "/me/sessions/{session_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Revoke a specific session",
)
async def revoke_session(
    session_id: uuid.UUID, user: ActiveUser, service: UserServiceDep
) -> MessageResponse:
    await service.revoke_session(user.id, session_id)
    return MessageResponse(message="Session revoked.")


__all__ = ["router"]
