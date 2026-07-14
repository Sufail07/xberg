"""FastAPI dependency wiring for the CSV import context."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from xberg.core.database import get_session
from xberg.modules.csv_import.application.services import CsvImportService
from xberg.modules.csv_import.infrastructure.adapters import TradeServiceImporter
from xberg.modules.csv_import.infrastructure.repositories import (
    SqlAlchemyImportRepository,
)
from xberg.modules.trades.application.services import TradeService
from xberg.modules.trades.infrastructure.repositories import SqlAlchemyTradeRepository

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_csv_import_service(session: SessionDep) -> CsvImportService:
    """Construct the CsvImportService with the trades importer wired in."""
    trade_service = TradeService(trades=SqlAlchemyTradeRepository(session))
    return CsvImportService(
        repo=SqlAlchemyImportRepository(session),
        importer=TradeServiceImporter(trade_service),
    )


CsvImportServiceDep = Annotated[CsvImportService, Depends(get_csv_import_service)]


__all__ = ["CsvImportServiceDep", "get_csv_import_service"]
