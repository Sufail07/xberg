"""Application ports for the trading-accounts context."""

from __future__ import annotations

from typing import Protocol

from xberg.shared.domain.enums import PlanTier

# Sentinel meaning "no limit" (mirrors subscriptions.Plan UNLIMITED).
UNLIMITED = -1


class PlanLimitReader(Protocol):
    """Reads the account quota for a plan tier.

    Returns the maximum number of trading accounts allowed, or ``UNLIMITED``
    (``-1``). Implemented over the ``plans`` table so limits stay data-driven.
    """

    async def max_accounts(self, tier: PlanTier) -> int: ...


__all__ = ["UNLIMITED", "PlanLimitReader"]
