"""Repository port for the trading-accounts context."""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod

from xberg.modules.trading_accounts.infrastructure.models import TradingAccount


class TradingAccountRepository(ABC):
    """Persistence operations for :class:`TradingAccount`."""

    @abstractmethod
    async def get(self, user_id: uuid.UUID, account_id: uuid.UUID) -> TradingAccount | None:
        """Fetch a single live account owned by the user."""

    @abstractmethod
    async def list_for_user(self, user_id: uuid.UUID) -> list[TradingAccount]:
        """List all live (non-deleted) accounts for the user."""

    @abstractmethod
    async def count_for_user(self, user_id: uuid.UUID) -> int:
        """Count the user's live accounts (for quota enforcement)."""

    @abstractmethod
    async def add(self, account: TradingAccount) -> TradingAccount: ...

    @abstractmethod
    async def flush(self) -> None: ...


__all__ = ["TradingAccountRepository"]
