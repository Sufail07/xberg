"""Reusable pagination, sorting and page-envelope primitives.

Used by every list endpoint so pagination behaves identically platform-wide.
``PageParams`` is a FastAPI-friendly query dependency; ``Page`` is the generic
response envelope; ``SortParams`` parses a ``sort`` query string like
``-entry_time`` (leading ``-`` = descending) against a whitelist of columns.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Annotated, Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel

T = TypeVar("T")

DEFAULT_PAGE_SIZE = 25
MAX_PAGE_SIZE = 200


@dataclass(slots=True)
class PageParams:
    """Offset/limit pagination parameters from query string."""

    page: int = 1
    size: int = DEFAULT_PAGE_SIZE

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    @property
    def limit(self) -> int:
        return self.size


def page_params(
    page: Annotated[int, Query(ge=1, description="1-based page number")] = 1,
    size: Annotated[
        int, Query(ge=1, le=MAX_PAGE_SIZE, description="Items per page")
    ] = DEFAULT_PAGE_SIZE,
) -> PageParams:
    """FastAPI dependency producing validated :class:`PageParams`."""
    return PageParams(page=page, size=size)


@dataclass(slots=True)
class SortField:
    field: str
    descending: bool


class SortParams:
    """Parses a comma-separated ``sort`` string against an allowlist.

    Example: ``sort=-entry_time,symbol`` → entry_time desc, symbol asc. Unknown
    fields are ignored (fail-safe) so a bad client cannot error the endpoint.
    """

    def __init__(self, raw: str | None, *, allowed: Sequence[str], default: str) -> None:
        self._allowed = set(allowed)
        self.fields: list[SortField] = self._parse(raw or default)
        if not self.fields:
            self.fields = self._parse(default)

    def _parse(self, raw: str) -> list[SortField]:
        result: list[SortField] = []
        for token in (t.strip() for t in raw.split(",")):
            if not token:
                continue
            descending = token.startswith("-")
            name = token[1:] if descending else token
            if name in self._allowed:
                result.append(SortField(field=name, descending=descending))
        return result


class PageMeta(BaseModel):
    """Pagination metadata included in every page envelope."""

    page: int
    size: int
    total: int
    pages: int


class Page(BaseModel, Generic[T]):
    """Generic paginated response envelope."""

    items: list[T]
    meta: PageMeta

    @classmethod
    def create(cls, items: list[T], *, total: int, params: PageParams) -> Page[T]:
        pages = (total + params.size - 1) // params.size if params.size else 0
        return cls(
            items=items,
            meta=PageMeta(page=params.page, size=params.size, total=total, pages=pages),
        )


__all__ = [
    "DEFAULT_PAGE_SIZE",
    "MAX_PAGE_SIZE",
    "Page",
    "PageMeta",
    "PageParams",
    "SortField",
    "SortParams",
    "page_params",
]
