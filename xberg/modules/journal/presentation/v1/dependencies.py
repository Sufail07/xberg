"""FastAPI dependency wiring for the journal context."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.core.database import get_session
from xberg.core.storage import get_storage_service
from xberg.modules.journal.application.services import JournalService
from xberg.modules.journal.infrastructure.adapters import StorageScreenshotPresigner
from xberg.modules.journal.infrastructure.repositories import (
    SqlAlchemyJournalRepository,
    SqlAlchemyTagRepository,
)

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_journal_service(session: SessionDep) -> JournalService:
    """Construct the JournalService wired to this request's session + storage."""
    return JournalService(
        journals=SqlAlchemyJournalRepository(session),
        tags=SqlAlchemyTagRepository(session),
        storage=StorageScreenshotPresigner(get_storage_service()),
    )


JournalServiceDep = Annotated[JournalService, Depends(get_journal_service)]


__all__ = ["JournalServiceDep", "get_journal_service"]
