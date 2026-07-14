"""Email body templates for auth flows.

Each helper returns an :class:`~xberg.core.email.EmailMessage` for a recipient,
building the action URL against the configured frontend base URL. Kept as simple
inline templates to avoid a filesystem dependency; can be swapped for Jinja file
templates without changing call sites.
"""

from __future__ import annotations

from xberg.core.config import settings
from xberg.core.email import EmailMessage

_STYLE = (
    "font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;"
    "max-width:480px;margin:0 auto;color:#0f172a;line-height:1.5"
)
_BTN = (
    "display:inline-block;padding:12px 20px;background:#2563eb;color:#fff;"
    "text-decoration:none;border-radius:8px;font-weight:600"
)


def _wrap(title: str, intro: str, url: str, cta: str, footer: str) -> str:
    return (
        f'<div style="{_STYLE}">'
        f'<h2 style="margin-bottom:8px">{title}</h2>'
        f"<p>{intro}</p>"
        f'<p style="margin:24px 0"><a href="{url}" style="{_BTN}">{cta}</a></p>'
        f'<p style="font-size:13px;color:#64748b">{footer}</p>'
        f'<p style="font-size:13px;color:#64748b">'
        f"If the button doesn't work, paste this link into your browser:<br>"
        f'<a href="{url}">{url}</a></p>'
        f"</div>"
    )


def verification_email(to: str, token: str) -> EmailMessage:
    """Build the email-verification message."""
    url = f"{settings.FRONTEND_BASE_URL}/verify-email?token={token}"
    subject = f"Verify your {settings.PROJECT_NAME} email"
    html = _wrap(
        f"Welcome to {settings.PROJECT_NAME}",
        "Confirm your email address to activate your account.",
        url,
        "Verify email",
        f"This link expires in {settings.EMAIL_VERIFICATION_EXPIRE_HOURS} hours.",
    )
    text = (
        f"Welcome to {settings.PROJECT_NAME}.\n"
        f"Verify your email: {url}\n"
        f"This link expires in {settings.EMAIL_VERIFICATION_EXPIRE_HOURS} hours."
    )
    return EmailMessage(to=to, subject=subject, html_body=html, text_body=text)


def password_reset_email(to: str, token: str) -> EmailMessage:
    """Build the password-reset message."""
    url = f"{settings.FRONTEND_BASE_URL}/reset-password?token={token}"
    subject = f"Reset your {settings.PROJECT_NAME} password"
    html = _wrap(
        "Reset your password",
        "We received a request to reset your password. If this wasn't you, "
        "you can safely ignore this email.",
        url,
        "Reset password",
        f"This link expires in {settings.PASSWORD_RESET_EXPIRE_HOURS} hours.",
    )
    text = (
        "Reset your password using the link below.\n"
        f"{url}\n"
        f"This link expires in {settings.PASSWORD_RESET_EXPIRE_HOURS} hours.\n"
        "If you didn't request this, ignore this email."
    )
    return EmailMessage(to=to, subject=subject, html_body=html, text_body=text)


__all__ = ["password_reset_email", "verification_email"]
