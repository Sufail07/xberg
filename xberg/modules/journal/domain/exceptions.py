"""Journal domain exceptions."""

from __future__ import annotations

from xberg.core.exceptions import ConflictError, NotFoundError, ValidationError


class JournalEntryNotFoundError(NotFoundError):
    """No journal entry exists for the referenced trade/user."""

    code = "journal_entry_not_found"


class TagNotFoundError(NotFoundError):
    """No tag matches the id for this user."""

    code = "tag_not_found"


class DuplicateTagError(ConflictError):
    """A tag with the same name already exists for this user."""

    code = "duplicate_tag"


class InvalidScreenshotError(ValidationError):
    """The screenshot upload request is invalid (bad content type/count)."""

    code = "invalid_screenshot"


__all__ = [
    "DuplicateTagError",
    "InvalidScreenshotError",
    "JournalEntryNotFoundError",
    "TagNotFoundError",
]
