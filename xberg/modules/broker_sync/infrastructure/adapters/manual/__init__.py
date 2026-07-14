"""Manual account adapter — a no-op sync source.

Manual accounts have no broker to poll; the adapter always returns an empty
result so the scheduler can treat every account uniformly without special-casing.
"""

from __future__ import annotations

from typing import Any

from xberg.modules.broker_sync.domain.services import BrokerAdapter, BrokerFetchResult
from xberg.shared.domain.enums import BrokerPlatform


class ManualAdapter(BrokerAdapter):
    """Adapter for manual accounts (nothing to fetch)."""

    platform = BrokerPlatform.MANUAL

    async def fetch_trades(
        self, credentials: dict[str, Any], cursor: dict[str, Any]
    ) -> BrokerFetchResult:
        return BrokerFetchResult(trades=[], cursor=cursor, balance=None)


__all__ = ["ManualAdapter"]
