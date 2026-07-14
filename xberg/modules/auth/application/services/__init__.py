"""AuthService — orchestrates all authentication use-cases.

Depends only on domain repository ports and application ports (hasher, token
issuer, OAuth provider, email sender), so it is fully unit-testable with fakes.
Persistence is committed by the request-scoped session (the FastAPI
``get_session`` dependency commits on success); the service flushes where it
needs DB-generated ids.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from xberg.core.config import settings
from xberg.core.email import EmailSender
from xberg.core.email.templates import password_reset_email, verification_email
from xberg.modules.auth.application.dto import (
    AuthenticatedUser,
    LoginCommand,
    OAuthLoginCommand,
    RefreshCommand,
    RegisterCommand,
    RegisterResult,
    RequestContext,
    TokenPair,
)
from xberg.modules.auth.application.ports import OAuthProvider, PasswordHasher, TokenIssuer
from xberg.modules.auth.domain.exceptions import (
    AccountInactiveError,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidTokenError,
    UserNotFoundError,
)
from xberg.modules.auth.domain.repositories import (
    OAuthAccountRepository,
    PasswordResetTokenRepository,
    RoleRepository,
    SessionRepository,
    UserRepository,
    VerificationTokenRepository,
)
from xberg.modules.auth.domain.value_objects import Email, Password
from xberg.modules.auth.infrastructure.models import (
    EmailVerificationToken,
    OAuthAccount,
    PasswordResetToken,
    RefreshToken,
    UserSession,
)
from xberg.modules.users.infrastructure.models import User

_DEFAULT_ROLE = "member"


def _now() -> datetime:
    return datetime.now(UTC)


class AuthService:
    """Application service for registration, login, tokens and password flows."""

    def __init__(
        self,
        *,
        users: UserRepository,
        roles: RoleRepository,
        oauth_accounts: OAuthAccountRepository,
        sessions: SessionRepository,
        verification_tokens: VerificationTokenRepository,
        reset_tokens: PasswordResetTokenRepository,
        hasher: PasswordHasher,
        tokens: TokenIssuer,
        email_sender: EmailSender,
        oauth_provider: OAuthProvider | None = None,
    ) -> None:
        self._users = users
        self._roles = roles
        self._oauth_accounts = oauth_accounts
        self._sessions = sessions
        self._verification_tokens = verification_tokens
        self._reset_tokens = reset_tokens
        self._hasher = hasher
        self._tokens = tokens
        self._email = email_sender
        self._oauth_provider = oauth_provider

    # -- Registration & verification ----------------------------------------
    async def register(self, cmd: RegisterCommand) -> RegisterResult:
        """Create a new account, assign the default role and send verification."""
        email = Email(cmd.email)
        Password(cmd.password)  # enforce strength policy

        if await self._users.get_by_email(email.value) is not None:
            raise EmailAlreadyRegisteredError()

        user = User(
            email=email.value,
            password_hash=self._hasher.hash(cmd.password),
            full_name=cmd.full_name,
        )
        # Assigning the collection initialises it in memory, so `_project` never
        # triggers a lazy load on this pending instance (async sessions forbid it).
        member_role = await self._roles.get_by_slug(_DEFAULT_ROLE)
        user.roles = [member_role] if member_role is not None else []

        await self._users.add(user)
        await self._users.flush()  # populate user.id

        raw_token = await self._create_verification_token(user.id)
        await self._email.send(verification_email(user.email, raw_token))

        return RegisterResult(
            user=self._project(user),
            verification_token=None if settings.is_production else raw_token,
        )

    async def verify_email(self, raw_token: str) -> None:
        """Consume an email-verification token and mark the user verified."""
        record = await self._verification_tokens.get_by_hash(
            self._tokens.hash_opaque_token(raw_token)
        )
        self._assert_token_usable(record)
        assert record is not None  # for type-checkers; guarded above

        user = await self._users.get_by_id(record.user_id)
        if user is None:
            raise UserNotFoundError()

        user.is_verified = True
        user.email_verified_at = _now()
        record.used_at = _now()

    async def resend_verification(self, email_str: str) -> str | None:
        """Re-issue a verification email (no-op response if user is unknown/verified)."""
        user = await self._users.get_by_email(Email(email_str).value)
        if user is None or user.is_verified:
            return None
        raw_token = await self._create_verification_token(user.id)
        await self._email.send(verification_email(user.email, raw_token))
        return None if settings.is_production else raw_token

    # -- Login / refresh / logout -------------------------------------------
    async def login(self, cmd: LoginCommand) -> tuple[TokenPair, AuthenticatedUser]:
        """Authenticate with email + password and issue a token pair."""
        user = await self._users.get_by_email(Email(cmd.email).value)
        if user is None or not user.has_password:
            raise InvalidCredentialsError()
        if not self._hasher.verify(cmd.password, user.password_hash or ""):
            raise InvalidCredentialsError()
        if not user.is_active:
            raise AccountInactiveError()

        # Transparently upgrade legacy hashes.
        if self._hasher.needs_rehash(user.password_hash or ""):
            user.password_hash = self._hasher.hash(cmd.password)

        user.last_login_at = _now()
        return await self._start_session(user, cmd.context)

    async def refresh(self, cmd: RefreshCommand) -> TokenPair:
        """Rotate a refresh token, returning a fresh token pair."""
        token_hash = self._tokens.hash_opaque_token(cmd.refresh_token)
        record = await self._sessions.get_refresh_token(token_hash)
        if record is None or record.revoked_at is not None:
            raise InvalidTokenError("Refresh token is invalid or revoked.")
        if record.expires_at <= _now():
            raise InvalidTokenError("Refresh token has expired.")

        session = await self._sessions.get_session(record.session_id)
        if session is None or not session.is_active:
            raise InvalidTokenError("Session is no longer active.")

        user = await self._users.get_by_id(record.user_id)
        if user is None or not user.is_active:
            raise InvalidTokenError("User is no longer active.")

        # Rotate: revoke the presented token and mint a replacement in-session.
        record.revoked_at = _now()
        new_refresh_raw, new_refresh = self._build_refresh_token(
            user_id=user.id, session_id=session.id, rotated_from=record.id
        )
        await self._sessions.add_refresh_token(new_refresh)
        session.last_seen_at = _now()

        access = self._issue_access(user, session.id)
        return TokenPair(
            access_token=access,
            refresh_token=new_refresh_raw,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def logout(self, refresh_token: str) -> None:
        """Revoke the session associated with a refresh token."""
        record = await self._sessions.get_refresh_token(
            self._tokens.hash_opaque_token(refresh_token)
        )
        if record is not None:
            await self._sessions.revoke_session(record.session_id, _now())

    # -- Password reset ------------------------------------------------------
    async def forgot_password(self, email_str: str) -> str | None:
        """Issue a password-reset token/email. Silent if the email is unknown."""
        user = await self._users.get_by_email(Email(email_str).value)
        if user is None:
            return None
        raw_token = self._tokens.generate_opaque_token()
        await self._reset_tokens.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=self._tokens.hash_opaque_token(raw_token),
                expires_at=_now() + timedelta(hours=settings.PASSWORD_RESET_EXPIRE_HOURS),
            )
        )
        await self._email.send(password_reset_email(user.email, raw_token))
        return None if settings.is_production else raw_token

    async def reset_password(self, raw_token: str, new_password: str) -> None:
        """Consume a reset token and set a new password."""
        Password(new_password)  # enforce strength policy
        record = await self._reset_tokens.get_by_hash(
            self._tokens.hash_opaque_token(raw_token)
        )
        self._assert_token_usable(record)
        assert record is not None

        user = await self._users.get_by_id(record.user_id)
        if user is None:
            raise UserNotFoundError()

        user.password_hash = self._hasher.hash(new_password)
        record.used_at = _now()

    # -- OAuth ---------------------------------------------------------------
    def oauth_authorization_url(self, state: str) -> str:
        """Return the provider authorization URL to redirect the user to."""
        if self._oauth_provider is None:
            raise InvalidTokenError("OAuth is not configured.")
        return self._oauth_provider.authorization_url(state)

    async def oauth_login(self, cmd: OAuthLoginCommand) -> tuple[TokenPair, AuthenticatedUser]:
        """Complete an OAuth code exchange, provisioning the user if needed."""
        if self._oauth_provider is None:
            raise InvalidTokenError("OAuth is not configured.")

        info = await self._oauth_provider.exchange_code(cmd.code)
        link = await self._oauth_accounts.get(info.provider, info.provider_account_id)

        if link is not None:
            user = await self._users.get_by_id(link.user_id)
            if user is None:
                raise UserNotFoundError()
        else:
            user = await self._users.get_by_email(Email(info.email).value)
            if user is None:
                user = User(
                    email=Email(info.email).value,
                    full_name=info.full_name,
                    avatar_url=info.avatar_url,
                    is_verified=info.email_verified,
                    email_verified_at=_now() if info.email_verified else None,
                )
                member_role = await self._roles.get_by_slug(_DEFAULT_ROLE)
                user.roles = [member_role] if member_role is not None else []
                await self._users.add(user)
                await self._users.flush()
            await self._oauth_accounts.add(
                OAuthAccount(
                    user_id=user.id,
                    provider=info.provider,
                    provider_account_id=info.provider_account_id,
                    email=info.email,
                )
            )

        if not user.is_active:
            raise AccountInactiveError()
        user.last_login_at = _now()
        return await self._start_session(user, cmd.context)

    # -- Internal helpers ----------------------------------------------------
    async def _start_session(
        self, user: User, ctx: RequestContext
    ) -> tuple[TokenPair, AuthenticatedUser]:
        session = UserSession(
            user_id=user.id,
            user_agent=ctx.user_agent,
            ip_address=ctx.ip_address,
            expires_at=_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            last_seen_at=_now(),
        )
        await self._sessions.add_session(session)
        await self._users.flush()  # populate session.id

        refresh_raw, refresh = self._build_refresh_token(
            user_id=user.id, session_id=session.id, rotated_from=None
        )
        await self._sessions.add_refresh_token(refresh)

        access = self._issue_access(user, session.id)
        pair = TokenPair(
            access_token=access,
            refresh_token=refresh_raw,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )
        return pair, self._project(user)

    def _build_refresh_token(
        self, *, user_id: uuid.UUID, session_id: uuid.UUID, rotated_from: uuid.UUID | None
    ) -> tuple[str, RefreshToken]:
        raw = self._tokens.generate_opaque_token()
        token = RefreshToken(
            user_id=user_id,
            session_id=session_id,
            token_hash=self._tokens.hash_opaque_token(raw),
            expires_at=_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            rotated_from_id=rotated_from,
        )
        return raw, token

    def _issue_access(self, user: User, session_id: uuid.UUID) -> str:
        roles = [role.slug for role in user.roles]
        scopes = sorted(
            {perm.slug for role in user.roles for perm in role.permissions}
        )
        return self._tokens.issue_access_token(
            subject=user.id,
            session_id=session_id,
            plan_tier=user.plan_tier.value,
            roles=roles,
            scopes=scopes,
        )

    async def _create_verification_token(self, user_id: uuid.UUID) -> str:
        raw = self._tokens.generate_opaque_token()
        await self._verification_tokens.add(
            EmailVerificationToken(
                user_id=user_id,
                token_hash=self._tokens.hash_opaque_token(raw),
                expires_at=_now()
                + timedelta(hours=settings.EMAIL_VERIFICATION_EXPIRE_HOURS),
            )
        )
        return raw

    @staticmethod
    def _assert_token_usable(
        record: EmailVerificationToken | PasswordResetToken | None,
    ) -> None:
        if record is None or record.used_at is not None:
            raise InvalidTokenError()
        if record.expires_at <= _now():
            raise InvalidTokenError("Token has expired.")

    @staticmethod
    def _project(user: User) -> AuthenticatedUser:
        return AuthenticatedUser(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            plan_tier=user.plan_tier.value,
            is_verified=user.is_verified,
            roles=[role.slug for role in user.roles],
        )


__all__ = ["AuthService"]
