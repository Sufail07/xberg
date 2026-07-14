"""Auth API router (v1).

Endpoints: register, verify-email, resend-verification, login, refresh, logout,
forgot/reset password, Google OAuth authorize + callback, and ``/me``. Domain
errors raised by :class:`AuthService` are translated to HTTP by the global
exception handlers registered in :mod:`xberg.core.exceptions`.
"""

from __future__ import annotations

import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from fastapi.responses import RedirectResponse

from xberg.core.config import settings
from xberg.modules.auth.application.dto import (
    LoginCommand,
    OAuthLoginCommand,
    RefreshCommand,
    RegisterCommand,
    RequestContext,
)
from xberg.modules.auth.presentation.v1.dependencies import (
    ActiveUser,
    AuthServiceDep,
    CurrentUser,
    client_context,
)
from xberg.modules.auth.presentation.v1.schemas import (
    ForgotPasswordRequest,
    GoogleAuthorizeUrlResponse,
    GoogleTokenRequest,
    LoginRequest,
    LoginResponse,
    LogoutRequest,
    MessageResponse,
    RefreshRequest,
    RegisterRequest,
    RegisterResponse,
    ResendVerificationRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserResponse,
    VerifyEmailRequest,
)

router = APIRouter()

ClientContext = Annotated[tuple[str | None, str | None], Depends(client_context)]


def _ctx(client: tuple[str | None, str | None]) -> RequestContext:
    ip, ua = client
    return RequestContext(ip_address=ip, user_agent=ua)


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new account",
)
async def register(body: RegisterRequest, service: AuthServiceDep) -> RegisterResponse:
    result = await service.register(
        RegisterCommand(email=body.email, password=body.password, full_name=body.full_name)
    )
    return RegisterResponse(
        user=UserResponse.model_validate(result.user),
        verification_token=result.verification_token,
    )


@router.post("/verify-email", response_model=MessageResponse, summary="Verify email address")
async def verify_email(body: VerifyEmailRequest, service: AuthServiceDep) -> MessageResponse:
    await service.verify_email(body.token)
    return MessageResponse(message="Email verified.")


@router.post(
    "/resend-verification",
    response_model=MessageResponse,
    summary="Resend the verification email",
)
async def resend_verification(
    body: ResendVerificationRequest, service: AuthServiceDep
) -> MessageResponse:
    debug = await service.resend_verification(body.email)
    return MessageResponse(message="If the account exists, a verification email was sent.",
                           debug_token=debug)


@router.post("/login", response_model=LoginResponse, summary="Log in with email & password")
async def login(
    body: LoginRequest, service: AuthServiceDep, client: ClientContext
) -> LoginResponse:
    tokens, user = await service.login(
        LoginCommand(email=body.email, password=body.password, context=_ctx(client))
    )
    return LoginResponse(
        user=UserResponse.model_validate(user),
        tokens=TokenResponse(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            expires_in=tokens.expires_in,
        ),
    )


@router.post("/refresh", response_model=TokenResponse, summary="Rotate refresh token")
async def refresh(
    body: RefreshRequest, service: AuthServiceDep, client: ClientContext
) -> TokenResponse:
    tokens = await service.refresh(
        RefreshCommand(refresh_token=body.refresh_token, context=_ctx(client))
    )
    return TokenResponse(
        access_token=tokens.access_token,
        refresh_token=tokens.refresh_token,
        expires_in=tokens.expires_in,
    )


@router.post("/logout", response_model=MessageResponse, summary="Revoke the current session")
async def logout(body: LogoutRequest, service: AuthServiceDep) -> MessageResponse:
    await service.logout(body.refresh_token)
    return MessageResponse(message="Logged out.")


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    summary="Request a password-reset email",
)
async def forgot_password(
    body: ForgotPasswordRequest, service: AuthServiceDep
) -> MessageResponse:
    debug = await service.forgot_password(body.email)
    return MessageResponse(
        message="If the account exists, a reset email was sent.", debug_token=debug
    )


@router.post("/reset-password", response_model=MessageResponse, summary="Reset password")
async def reset_password(
    body: ResetPasswordRequest, service: AuthServiceDep
) -> MessageResponse:
    await service.reset_password(body.token, body.new_password)
    return MessageResponse(message="Password updated.")


@router.get("/google/authorize", summary="Start Google OAuth login")
async def google_authorize(request: Request, service: AuthServiceDep) -> RedirectResponse:
    state = secrets.token_urlsafe(24)
    url = service.oauth_authorization_url(state)
    response = RedirectResponse(url=url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
    # CSRF protection: bind state to the browser via a short-lived cookie.
    response.set_cookie(
        "oauth_state",
        state,
        max_age=600,
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
    )
    return response


@router.get("/google/callback", summary="Google OAuth callback")
async def google_callback(
    request: Request,
    service: AuthServiceDep,
    client: ClientContext,
    code: Annotated[str, Query()],
    state: Annotated[str, Query()],
) -> LoginResponse:
    expected = request.cookies.get("oauth_state")
    if not expected or not secrets.compare_digest(expected, state):
        from xberg.modules.auth.domain.exceptions import OAuthError

        raise OAuthError("Invalid OAuth state.")
    tokens, user = await service.oauth_login(
        OAuthLoginCommand(code=code, context=_ctx(client))
    )
    return LoginResponse(
        user=UserResponse.model_validate(user),
        tokens=TokenResponse(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            expires_in=tokens.expires_in,
        ),
    )


@router.get(
    "/google/authorize-url",
    response_model=GoogleAuthorizeUrlResponse,
    summary="Get the Google consent URL (BFF flow, no redirect)",
)
async def google_authorize_url(
    service: AuthServiceDep, state: Annotated[str, Query(min_length=1)]
) -> GoogleAuthorizeUrlResponse:
    """Return the provider consent URL for a BFF-driven flow.

    Unlike ``/google/authorize`` (which 307-redirects the browser and sets a
    backend CSRF cookie), this returns JSON so the Next.js BFF can own the
    ``state`` cookie on its own origin and perform the redirect itself.
    """
    return GoogleAuthorizeUrlResponse(url=service.oauth_authorization_url(state))


@router.post(
    "/google/token",
    response_model=LoginResponse,
    summary="Exchange a Google auth code for tokens (BFF flow)",
)
async def google_token(
    body: GoogleTokenRequest, service: AuthServiceDep, client: ClientContext
) -> LoginResponse:
    """Complete the OAuth code exchange for the BFF.

    The frontend BFF validates the CSRF ``state`` against its own cookie before
    calling this, so only the ``code`` is needed here. Returns the same
    ``LoginResponse`` as email/password login; the BFF moves the tokens into
    httpOnly cookies.
    """
    tokens, user = await service.oauth_login(
        OAuthLoginCommand(code=body.code, context=_ctx(client))
    )
    return LoginResponse(
        user=UserResponse.model_validate(user),
        tokens=TokenResponse(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            expires_in=tokens.expires_in,
        ),
    )


@router.get("/me", response_model=UserResponse, summary="Current authenticated user")
async def me(user: CurrentUser) -> UserResponse:
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        plan_tier=user.plan_tier.value,
        is_verified=user.is_verified,
        roles=[role.slug for role in user.roles],
    )


__all__ = ["router"]
