"""CSV import domain exceptions."""

from __future__ import annotations

from xberg.core.exceptions import ConflictError, NotFoundError, ValidationError


class ImportBatchNotFoundError(NotFoundError):
    """No import batch matches the id for this user."""

    code = "import_batch_not_found"


class EmptyFileError(ValidationError):
    """The uploaded file has no parseable data rows."""

    code = "empty_import_file"


class UnmappableColumnsError(ValidationError):
    """Required trade fields could not be resolved from the CSV headers."""

    code = "unmappable_columns"


class ImportNotCommittableError(ConflictError):
    """The batch is not in a state that can be committed."""

    code = "import_not_committable"


class MalformedCsvError(ValidationError):
    """The file could not be parsed as CSV."""

    code = "malformed_csv"


__all__ = [
    "EmptyFileError",
    "ImportBatchNotFoundError",
    "ImportNotCommittableError",
    "MalformedCsvError",
    "UnmappableColumnsError",
]
