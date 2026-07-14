"""Pure CSV parsing engine — sniff, auto-map, normalize.

Framework-free and I/O-free: given raw CSV text and a ``resolver`` (header →
canonical field), it detects the dialect, auto-maps columns, and normalizes each
row into a canonical dict with parsed Decimals/datetimes/direction. The
application layer supplies the resolver (from the broker-template synonym table)
and persists the staged rows.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from dateutil import parser as date_parser

from xberg.shared.domain.enums import TradeDirection

Resolver = Callable[[str], str | None]

_LONG_TOKENS = {"buy", "long", "b", "bought", "buytoopen", "0"}
_SHORT_TOKENS = {"sell", "short", "s", "sold", "selltoopen", "1"}
_DECIMAL_FIELDS = {
    "entry_price",
    "exit_price",
    "position_size",
    "stop_loss",
    "take_profit",
    "commission",
    "swap",
    "pnl",
}
_DATETIME_FIELDS = {"entry_time", "exit_time"}


@dataclass(slots=True)
class ParsedTable:
    headers: list[str]
    rows: list[dict[str, str]]


@dataclass(slots=True)
class NormalizedRow:
    row_number: int
    raw: dict[str, str]
    normalized: dict[str, Any]
    errors: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return not self.errors


class CsvParser:
    """Detects dialect and parses CSV text into a header/rows table."""

    @staticmethod
    def parse(text: str) -> ParsedTable:
        # Strip a UTF-8 BOM if present.
        if text.startswith("﻿"):
            text = text.lstrip("﻿")
        sample = text[:4096]
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel  # sensible default (comma)
        reader = csv.reader(io.StringIO(text), dialect)
        rows_raw = [r for r in reader if any(cell.strip() for cell in r)]
        if not rows_raw:
            return ParsedTable(headers=[], rows=[])
        headers = [h.strip() for h in rows_raw[0]]
        data: list[dict[str, str]] = []
        for raw in rows_raw[1:]:
            record = {headers[i]: (raw[i].strip() if i < len(raw) else "") for i in range(len(headers))}
            data.append(record)
        return ParsedTable(headers=headers, rows=data)


class FieldMapper:
    """Auto-detects a header→canonical-field mapping using a resolver."""

    @staticmethod
    def auto_map(
        headers: list[str], resolver: Resolver, template_map: dict[str, str] | None = None
    ) -> dict[str, str]:
        """Return {header: canonical_field}. Template map takes precedence."""
        from xberg.modules.csv_import.infrastructure.adapters.templates import (
            normalize_header,
        )

        mapping: dict[str, str] = {}
        template_map = template_map or {}
        for header in headers:
            norm = normalize_header(header)
            if norm in template_map:
                mapping[header] = template_map[norm]
                continue
            canonical = resolver(header)
            if canonical is not None and canonical not in mapping.values():
                mapping[header] = canonical
        return mapping


class RowNormalizer:
    """Normalizes raw string rows into canonical typed dicts."""

    @staticmethod
    def normalize(
        rows: list[dict[str, str]], mapping: dict[str, str]
    ) -> list[NormalizedRow]:
        results: list[NormalizedRow] = []
        # Invert to canonical → header for lookup (last wins on conflicts).
        canon_to_header = {v: k for k, v in mapping.items()}
        for idx, raw in enumerate(rows, start=1):
            norm: dict[str, Any] = {}
            errors: list[str] = []
            for canonical, header in canon_to_header.items():
                value = raw.get(header, "").strip()
                if value == "":
                    continue
                try:
                    norm[canonical] = RowNormalizer._coerce(canonical, value)
                except (InvalidOperation, ValueError, OverflowError):
                    errors.append(f"Invalid value for {canonical!r}: {value!r}")
            RowNormalizer._validate_required(norm, errors)
            results.append(
                NormalizedRow(row_number=idx, raw=raw, normalized=norm, errors=errors)
            )
        return results

    @staticmethod
    def _coerce(canonical: str, value: str) -> Any:
        if canonical in _DECIMAL_FIELDS:
            return str(RowNormalizer._to_decimal(value))
        if canonical in _DATETIME_FIELDS:
            return RowNormalizer._to_datetime(value).isoformat()
        if canonical == "direction":
            return RowNormalizer._to_direction(value).value
        return value

    @staticmethod
    def _to_decimal(value: str) -> Decimal:
        cleaned = value.replace(",", "").replace("$", "").replace(" ", "")
        if cleaned.startswith("(") and cleaned.endswith(")"):
            cleaned = "-" + cleaned[1:-1]  # accounting negatives
        return Decimal(cleaned)

    @staticmethod
    def _to_datetime(value: str) -> datetime:
        return date_parser.parse(value)

    @staticmethod
    def _to_direction(value: str) -> TradeDirection:
        token = "".join(ch for ch in value.lower() if ch.isalnum())
        if token in _LONG_TOKENS:
            return TradeDirection.LONG
        if token in _SHORT_TOKENS:
            return TradeDirection.SHORT
        raise ValueError(f"Unrecognised direction: {value!r}")

    @staticmethod
    def _validate_required(norm: dict[str, Any], errors: list[str]) -> None:
        from xberg.modules.csv_import.infrastructure.adapters.templates import (
            REQUIRED_FIELDS,
        )

        for req in REQUIRED_FIELDS:
            if req not in norm:
                errors.append(f"Missing required field: {req}")


__all__ = [
    "CsvParser",
    "FieldMapper",
    "NormalizedRow",
    "ParsedTable",
    "Resolver",
    "RowNormalizer",
]
