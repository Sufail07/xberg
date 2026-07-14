"""Custom SQLAlchemy column types shared across modules."""

from __future__ import annotations

from typing import Any

from sqlalchemy import String
from sqlalchemy.engine import Dialect
from sqlalchemy.types import TypeDecorator

from xberg.core.security.encryption import decrypt_json, encrypt_json


class EncryptedJSON(TypeDecorator[dict[str, Any]]):
    """A JSON column whose value is encrypted at rest.

    Stores an opaque Fernet token in a ``TEXT`` column while presenting a plain
    ``dict`` to the application. Used for broker credentials and any other secret
    structured payload so plaintext never lands in the database or backups.
    """

    impl = String
    cache_ok = True

    def process_bind_param(
        self, value: dict[str, Any] | None, dialect: Dialect
    ) -> str | None:
        if value is None:
            return None
        return encrypt_json(value)

    def process_result_value(
        self, value: str | None, dialect: Dialect
    ) -> dict[str, Any] | None:
        if value is None:
            return None
        return decrypt_json(value)


__all__ = ["EncryptedJSON"]
