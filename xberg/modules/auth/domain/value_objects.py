"""Auth domain value objects.

Small immutable types that carry validation invariants. :class:`Email`
normalises + validates addresses; :class:`Password` enforces the strength policy
at construction so an invalid password can never reach the hasher.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from xberg.modules.auth.domain.exceptions import WeakPasswordError

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_MIN_PASSWORD_LENGTH = 8
_MAX_PASSWORD_LENGTH = 128


@dataclass(frozen=True, slots=True)
class Email:
    """A normalised, syntactically-valid email address."""

    value: str

    def __post_init__(self) -> None:
        normalized = self.value.strip().lower()
        if not _EMAIL_RE.match(normalized):
            from xberg.core.exceptions import ValidationError

            raise ValidationError("Invalid email address.", code="invalid_email")
        object.__setattr__(self, "value", normalized)

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True, slots=True)
class Password:
    """A plaintext password that satisfies the strength policy.

    Held only transiently in memory to hand to the hasher — never persisted.
    """

    value: str

    def __post_init__(self) -> None:
        pwd = self.value
        if not (_MIN_PASSWORD_LENGTH <= len(pwd) <= _MAX_PASSWORD_LENGTH):
            raise WeakPasswordError(
                f"Password must be between {_MIN_PASSWORD_LENGTH} and "
                f"{_MAX_PASSWORD_LENGTH} characters."
            )
        if not any(c.isalpha() for c in pwd) or not any(c.isdigit() for c in pwd):
            raise WeakPasswordError("Password must contain both letters and numbers.")

    def __str__(self) -> str:  # pragma: no cover - avoid accidental logging
        return "********"


__all__ = ["Email", "Password"]
