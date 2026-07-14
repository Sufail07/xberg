"""CsvImportService — upload, preview, remap and commit CSV trade imports.

Pipeline: **upload** parses + auto-maps + normalizes rows into a staging batch;
**preview** reports valid/invalid/duplicate counts and a sample; **remap** lets the
user override the column mapping and re-stages; **commit** hands the valid rows to
the trades module (which dedupes against the DB) atomically — any failure rolls
back the whole request so no partial import is left behind.
"""

from __future__ import annotations

import uuid

from xberg.modules.csv_import.application.dto import (
    BatchPreview,
    BatchSummary,
    CommitResult,
    RowPreview,
    UploadCommand,
)
from xberg.modules.csv_import.application.ports import ImportedTradeRow, TradeImporter
from xberg.modules.csv_import.domain.exceptions import (
    EmptyFileError,
    ImportBatchNotFoundError,
    ImportNotCommittableError,
    UnmappableColumnsError,
)
from xberg.modules.csv_import.domain.repositories import ImportRepository
from xberg.modules.csv_import.domain.services import (
    CsvParser,
    FieldMapper,
    NormalizedRow,
    RowNormalizer,
)
from xberg.modules.csv_import.infrastructure.adapters.templates import (
    REQUIRED_FIELDS,
    get_template,
    synonym_for,
)
from xberg.modules.csv_import.infrastructure.models import (
    ImportBatch,
    ImportRow,
    ImportRowStatus,
    ImportStatus,
)
from xberg.modules.trading_accounts.domain.exceptions import (
    TradingAccountNotFoundError,
)

_SAMPLE_SIZE = 20


class CsvImportService:
    """Application service orchestrating the CSV import lifecycle."""

    def __init__(self, *, repo: ImportRepository, importer: TradeImporter) -> None:
        self._repo = repo
        self._importer = importer

    # -- Upload --------------------------------------------------------------
    async def upload(self, user_id: uuid.UUID, cmd: UploadCommand) -> BatchPreview:
        if not await self._repo.account_belongs_to_user(user_id, cmd.account_id):
            raise TradingAccountNotFoundError()

        table = CsvParser.parse(cmd.content)
        if not table.headers or not table.rows:
            raise EmptyFileError("The uploaded file contains no data rows.")

        template = get_template(cmd.broker_template)
        mapping = FieldMapper.auto_map(table.headers, synonym_for, template.header_map)
        self._assert_mappable(mapping)

        normalized = RowNormalizer.normalize(table.rows, mapping)
        self._mark_duplicates(normalized)

        batch = ImportBatch(
            user_id=user_id,
            account_id=cmd.account_id,
            filename=cmd.filename,
            broker_template=template.key,
            status=ImportStatus.PREVIEW,
            column_mapping=mapping,
            total_rows=len(normalized),
            valid_rows=sum(1 for r in normalized if _status(r) == ImportRowStatus.VALID),
            duplicate_rows=sum(
                1 for r in normalized if _status(r) == ImportRowStatus.DUPLICATE
            ),
        )
        await self._repo.add_batch(batch)
        await self._repo.flush()  # populate batch.id
        await self._persist_rows(batch.id, normalized)
        return await self._build_preview(batch, normalized)

    # -- Preview / remap -----------------------------------------------------
    async def get_preview(self, user_id: uuid.UUID, batch_id: uuid.UUID) -> BatchPreview:
        batch = await self._require_batch(user_id, batch_id)
        rows = await self._repo.get_rows(batch_id)
        normalized = [_row_to_normalized(r) for r in rows]
        return await self._build_preview(batch, normalized, detected_headers=None)

    async def update_mapping(
        self, user_id: uuid.UUID, batch_id: uuid.UUID, mapping: dict[str, str]
    ) -> BatchPreview:
        batch = await self._require_batch(user_id, batch_id)
        if batch.status not in {ImportStatus.PREVIEW, ImportStatus.MAPPING}:
            raise ImportNotCommittableError("Batch mapping can no longer be changed.")
        self._assert_mappable(mapping)

        existing = await self._repo.get_rows(batch_id)
        raw_rows = [r.raw for r in sorted(existing, key=lambda r: r.row_number)]
        normalized = RowNormalizer.normalize(raw_rows, mapping)
        self._mark_duplicates(normalized)

        await self._repo.clear_rows(batch_id)
        batch.column_mapping = mapping
        batch.total_rows = len(normalized)
        batch.valid_rows = sum(1 for r in normalized if _status(r) == ImportRowStatus.VALID)
        batch.duplicate_rows = sum(
            1 for r in normalized if _status(r) == ImportRowStatus.DUPLICATE
        )
        await self._repo.flush()
        await self._persist_rows(batch_id, normalized)
        return await self._build_preview(batch, normalized)

    # -- Commit --------------------------------------------------------------
    async def commit(self, user_id: uuid.UUID, batch_id: uuid.UUID) -> CommitResult:
        batch = await self._require_batch(user_id, batch_id)
        if batch.status not in {ImportStatus.PREVIEW, ImportStatus.MAPPING}:
            raise ImportNotCommittableError("This batch has already been processed.")

        rows = await self._repo.get_rows(batch_id)
        importable = [r for r in rows if r.status == ImportRowStatus.VALID]
        skipped_invalid = sum(1 for r in rows if r.status == ImportRowStatus.INVALID)

        try:
            outcome = await self._importer.import_rows(
                user_id,
                batch.account_id,
                [ImportedTradeRow(normalized=r.normalized) for r in importable],
            )
        except Exception:
            batch.status = ImportStatus.FAILED
            batch.error = "Import failed; transaction rolled back."
            # Re-raise so the request-scoped session rolls back atomically.
            raise

        # Mark imported rows and finalise the batch.
        for row, created_id in zip(importable, outcome.created_ids, strict=False):
            row.status = ImportRowStatus.IMPORTED
            row.trade_id = created_id
        batch.status = ImportStatus.COMMITTED
        batch.imported_rows = outcome.created
        batch.duplicate_rows = max(batch.duplicate_rows, outcome.duplicates)
        await self._repo.flush()

        return CommitResult(
            batch_id=batch_id,
            imported=outcome.created,
            duplicates=outcome.duplicates,
            skipped_invalid=skipped_invalid,
        )

    async def list_batches(self, user_id: uuid.UUID) -> list[BatchSummary]:
        batches = await self._repo.list_batches(user_id)
        return [
            BatchSummary(
                id=b.id,
                account_id=b.account_id,
                filename=b.filename,
                status=b.status.value,
                broker_template=b.broker_template,
                total_rows=b.total_rows,
                valid_rows=b.valid_rows,
                duplicate_rows=b.duplicate_rows,
                imported_rows=b.imported_rows,
                created_at=b.created_at,
            )
            for b in batches
        ]

    # -- helpers -------------------------------------------------------------
    @staticmethod
    def _assert_mappable(mapping: dict[str, str]) -> None:
        mapped_fields = set(mapping.values())
        missing = [f for f in REQUIRED_FIELDS if f not in mapped_fields]
        if missing:
            raise UnmappableColumnsError(
                "Could not resolve required columns from the file.",
                details={"missing": missing},
            )

    @staticmethod
    def _mark_duplicates(rows: list[NormalizedRow]) -> None:
        """Flag rows whose external_trade_id repeats earlier in the batch."""
        seen: set[str] = set()
        for row in rows:
            if not row.is_valid:
                continue
            ext = row.normalized.get("external_trade_id")
            if ext:
                if ext in seen:
                    row.errors.append("__duplicate__")
                else:
                    seen.add(ext)

    async def _persist_rows(
        self, batch_id: uuid.UUID, normalized: list[NormalizedRow]
    ) -> None:
        orm_rows = [
            ImportRow(
                batch_id=batch_id,
                row_number=r.row_number,
                raw=r.raw,
                normalized=r.normalized,
                status=_status(r),
                error=_error_text(r),
            )
            for r in normalized
        ]
        await self._repo.add_rows(orm_rows)
        await self._repo.flush()

    async def _require_batch(
        self, user_id: uuid.UUID, batch_id: uuid.UUID
    ) -> ImportBatch:
        batch = await self._repo.get_batch(user_id, batch_id)
        if batch is None:
            raise ImportBatchNotFoundError()
        return batch

    async def _build_preview(
        self,
        batch: ImportBatch,
        normalized: list[NormalizedRow],
        *,
        detected_headers: list[str] | None = ...,  # type: ignore[assignment]
    ) -> BatchPreview:
        headers = (
            list(batch.column_mapping.keys())
            if detected_headers is ...
            else (detected_headers or [])
        )
        sample = [
            RowPreview(
                row_number=r.row_number,
                normalized=r.normalized,
                status=_status(r).value,
                error=_error_text(r),
            )
            for r in normalized[:_SAMPLE_SIZE]
        ]
        return BatchPreview(
            batch_id=batch.id,
            account_id=batch.account_id,
            filename=batch.filename,
            status=batch.status.value,
            broker_template=batch.broker_template,
            detected_headers=headers,
            column_mapping=dict(batch.column_mapping),
            total_rows=len(normalized),
            valid_rows=sum(1 for r in normalized if _status(r) == ImportRowStatus.VALID),
            invalid_rows=sum(1 for r in normalized if _status(r) == ImportRowStatus.INVALID),
            duplicate_rows=sum(
                1 for r in normalized if _status(r) == ImportRowStatus.DUPLICATE
            ),
            sample=sample,
        )


# --- module-level row helpers -----------------------------------------------
def _status(row: NormalizedRow) -> ImportRowStatus:
    if "__duplicate__" in row.errors:
        return ImportRowStatus.DUPLICATE
    return ImportRowStatus.VALID if row.is_valid else ImportRowStatus.INVALID


def _error_text(row: NormalizedRow) -> str | None:
    real = [e for e in row.errors if e != "__duplicate__"]
    return "; ".join(real) if real else None


def _row_to_normalized(orm_row: ImportRow) -> NormalizedRow:
    errors: list[str] = []
    if orm_row.status == ImportRowStatus.INVALID and orm_row.error:
        errors.append(orm_row.error)
    if orm_row.status == ImportRowStatus.DUPLICATE:
        errors.append("__duplicate__")
    return NormalizedRow(
        row_number=orm_row.row_number,
        raw=dict(orm_row.raw),
        normalized=dict(orm_row.normalized),
        errors=errors,
    )


__all__ = ["CsvImportService"]
