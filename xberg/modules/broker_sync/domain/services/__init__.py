"""Broker adapter port and shared transfer types.

A :class:`BrokerAdapter` knows how to authenticate to one broker platform and
fetch closed trades since a cursor watermark. Adapters return
:class:`BrokerTrade` records in the platform-neutral shape the sync service maps
onto ``CreateTradeCommand``; they never touch the database.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Any

from xberg.shared.domain.enums import BrokerPlatform, TradeDirection


@dataclass(slots=True)
class BrokerTrade:
    """A platform-neutral closed trade fetched from a broker."""

    external_trade_id: str
    symbol: str
    direction: TradeDirection
    position_size: Decimal
    entry_price: Decimal | None = None
    exit_price: Decimal | None = None
    entry_time: datetime | None = None
    exit_time: datetime | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None
    commission: Decimal = Decimal("0")
    swap: Decimal = Decimal("0")
    pnl: Decimal | None = None


@dataclass(slots=True)
class BrokerFetchResult:
    """Trades fetched in one sync run plus the advanced cursor and balance."""

    trades: list[BrokerTrade] = field(default_factory=list)
    cursor: dict[str, Any] = field(default_factory=dict)
    balance: Decimal | None = None


class BrokerAdapter(ABC):
    """Port implemented by each broker platform integration."""

    platform: BrokerPlatform

    @abstractmethod
    async def fetch_trades(
        self, credentials: dict[str, Any], cursor: dict[str, Any]
    ) -> BrokerFetchResult:
        """Fetch closed trades since ``cursor``; return trades + new cursor.

        Must raise :class:`BrokerUnavailableError` on auth/transport failure and
        :class:`MissingCredentialsError` when required credentials are absent.
        """


__all__ = ["BrokerAdapter", "BrokerFetchResult", "BrokerTrade"]
