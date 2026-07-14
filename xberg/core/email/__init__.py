"""Transactional email sending.

A small abstraction over email delivery so the application depends on the
:class:`EmailSender` interface, not a concrete transport. Two implementations are
provided: :class:`ConsoleEmailSender` (logs the message; the default locally) and
:class:`SmtpEmailSender` (stdlib SMTP, run off the event loop). Message bodies are
produced by the helpers in :mod:`xberg.core.email.templates`.
"""

from __future__ import annotations

import smtplib
from abc import ABC, abstractmethod
from dataclasses import dataclass
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import anyio

from xberg.core.config import settings
from xberg.core.logging import get_logger

logger = get_logger("xberg.email")


@dataclass(slots=True)
class EmailMessage:
    """A renderable email ready for delivery."""

    to: str
    subject: str
    html_body: str
    text_body: str


class EmailSender(ABC):
    """Interface for delivering transactional emails."""

    @abstractmethod
    async def send(self, message: EmailMessage) -> None:
        """Deliver a single email message."""


class ConsoleEmailSender(EmailSender):
    """Development sender that logs the email instead of delivering it."""

    async def send(self, message: EmailMessage) -> None:
        logger.info(
            "email_sent_console",
            to=message.to,
            subject=message.subject,
            preview=message.text_body[:280],
        )


class SmtpEmailSender(EmailSender):
    """SMTP sender using the stdlib client, executed in a worker thread."""

    async def send(self, message: EmailMessage) -> None:
        await anyio.to_thread.run_sync(self._send_sync, message)

    def _send_sync(self, message: EmailMessage) -> None:
        mime = MIMEMultipart("alternative")
        mime["Subject"] = message.subject
        mime["From"] = settings.EMAIL_FROM
        mime["To"] = message.to
        mime.attach(MIMEText(message.text_body, "plain", "utf-8"))
        mime.attach(MIMEText(message.html_body, "html", "utf-8"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as client:
            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                client.starttls()
                client.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            client.send_message(mime)
        logger.info("email_sent_smtp", to=message.to, subject=message.subject)


def get_email_sender() -> EmailSender:
    """Return the configured email sender.

    Uses console logging locally / in tests and real SMTP everywhere else.
    """
    if settings.ENVIRONMENT in {"local", "test"} and not settings.SMTP_USER:
        return ConsoleEmailSender()
    return SmtpEmailSender()


__all__ = [
    "ConsoleEmailSender",
    "EmailMessage",
    "EmailSender",
    "SmtpEmailSender",
    "get_email_sender",
]
