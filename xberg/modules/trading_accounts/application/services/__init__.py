"""TradingAccountService — CRUD, quota enforcement and portfolio aggregation.

Business rules enforced here:
* Plan quota — creating an account is rejected once the user's plan account
  limit is reached (``UNLIMITED`` bypasses).
* Manual vs sync — manual accounts must not carry credentials; sync accounts may.
* Credential secrecy — plaintext credentials only ever flow *in*; they are
  encrypted at persistence (via the ``EncryptedJSON`` column) and never appear in
  any DTO returned to the caller.
"""

from __future__ import annotations

import uuid
from collections import OrderedDict
from decimal import Decimal

from xberg.modules.trading_accounts.application.dto import (
    AccountView,
    CreateAccountCommand,
    CurrencyTotal,
    PortfolioSummary,
    UpdateAccountCommand,
)
from xberg.modules.trading_accounts.application.ports import UNLIMITED, PlanLimitReader
from xberg.modules.trading_accounts.domain.events import (
    TradingAccountCreated,
    TradingAccountCredentialsUpdated,
    TradingAccountDeleted,
)
from xberg.modules.trading_accounts.domain.exceptions import (
    AccountLimitReachedError,
    ManualAccountCredentialsError,
    TradingAccountNotFoundError,
)
from xberg.modules.trading_accounts.domain.repositories import TradingAccountRepository
from xberg.modules.trading_accounts.infrastructure.models import TradingAccount
from xberg.shared.domain.enums import BrokerPlatform, PlanTier, SyncStatus


class TradingAccountService:
    """Application service for managing a user's trading accounts."""

    def __init__(
        self,
        *,
        accounts: TradingAccountRepository,
        plan_limits: PlanLimitReader,
    ) -> None:
        self._accounts = accounts
        self._plan_limits = plan_limits

    async def create(
        self, user_id: uuid.UUID, tier: PlanTier, cmd: CreateAccountCommand
    ) -> AccountView:
        await self._enforce_quota(user_id, tier)

        is_manual = cmd.platform == BrokerPlatform.MANUAL
        if is_manual and cmd.credentials:
            raise ManualAccountCredentialsError(
                "Manual accounts cannot store broker credentials."
            )

        account = TradingAccount(
            user_id=user_id,
            name=cmd.name.strip(),
            platform=cmd.platform,
            account_type=cmd.account_type,
            currency=cmd.currency,
            initial_balance=cmd.initial_balance,
            current_balance=cmd.initial_balance,
            server=cmd.server,
            external_account_id=cmd.external_account_id,
            credentials_enc=cmd.credentials if (cmd.credentials and not is_manual) else None,
            # Manual accounts are always "active"; sync accounts start pending.
            sync_status=SyncStatus.DISABLED if is_manual else SyncStatus.PENDING,
        )
        await self._accounts.add(account)
        await self._accounts.flush()
        _ = TradingAccountCreated(
            account_id=account.id, user_id=user_id, platform=account.platform
        )
        return self._view(account)

    async def get(self, user_id: uuid.UUID, account_id: uuid.UUID) -> AccountView:
        return self._view(await self._require(user_id, account_id))

    async def list(self, user_id: uuid.UUID) -> list[AccountView]:
        accounts = await self._accounts.list_for_user(user_id)
        return [self._view(a) for a in accounts]

    async def portfolio(self, user_id: uuid.UUID) -> PortfolioSummary:
        accounts = await self._accounts.list_for_user(user_id)
        views = [self._view(a) for a in accounts]

        # Group balances by currency (no cross-currency FX summation).
        buckets: OrderedDict[str, CurrencyTotal] = OrderedDict()
        for a in accounts:
            cur = a.currency.value
            bucket = buckets.get(cur)
            if bucket is None:
                bucket = CurrencyTotal(cur, Decimal("0"), Decimal("0"), Decimal("0"))
                buckets[cur] = bucket
            bucket.initial_balance += a.initial_balance
            bucket.current_balance += a.current_balance
            bucket.pnl += a.current_balance - a.initial_balance

        return PortfolioSummary(
            account_count=len(views),
            accounts=views,
            totals_by_currency=list(buckets.values()),
        )

    async def update(
        self, user_id: uuid.UUID, account_id: uuid.UUID, cmd: UpdateAccountCommand
    ) -> AccountView:
        account = await self._require(user_id, account_id)
        if cmd.name is not None:
            account.name = cmd.name.strip()
        if cmd.account_type is not None:
            account.account_type = cmd.account_type
        if cmd.currency is not None:
            account.currency = cmd.currency
        if cmd.initial_balance is not None:
            account.initial_balance = cmd.initial_balance
        if cmd.current_balance is not None:
            account.current_balance = cmd.current_balance
        if cmd.server is not None:
            account.server = cmd.server or None
        await self._accounts.flush()
        return self._view(account)

    async def update_credentials(
        self, user_id: uuid.UUID, account_id: uuid.UUID, credentials: dict[str, str]
    ) -> AccountView:
        account = await self._require(user_id, account_id)
        if account.platform == BrokerPlatform.MANUAL:
            raise ManualAccountCredentialsError(
                "Manual accounts cannot store broker credentials."
            )
        account.credentials_enc = credentials
        # New credentials → account should be (re)synced.
        account.sync_status = SyncStatus.PENDING
        account.last_sync_error = None
        await self._accounts.flush()
        _ = TradingAccountCredentialsUpdated(account_id=account.id, user_id=user_id)
        return self._view(account)

    async def delete(self, user_id: uuid.UUID, account_id: uuid.UUID) -> None:
        account = await self._require(user_id, account_id)
        account.soft_delete()
        await self._accounts.flush()
        _ = TradingAccountDeleted(account_id=account.id, user_id=user_id)

    # -- helpers -------------------------------------------------------------
    async def _enforce_quota(self, user_id: uuid.UUID, tier: PlanTier) -> None:
        limit = await self._plan_limits.max_accounts(tier)
        if limit == UNLIMITED:
            return
        current = await self._accounts.count_for_user(user_id)
        if current >= limit:
            raise AccountLimitReachedError(
                f"Your plan allows up to {limit} trading account(s).",
                details={"limit": limit, "current": current, "tier": tier.value},
            )

    async def _require(self, user_id: uuid.UUID, account_id: uuid.UUID) -> TradingAccount:
        account = await self._accounts.get(user_id, account_id)
        if account is None:
            raise TradingAccountNotFoundError()
        return account

    @staticmethod
    def _view(account: TradingAccount) -> AccountView:
        return AccountView(
            id=account.id,
            name=account.name,
            platform=account.platform,
            account_type=account.account_type,
            currency=account.currency,
            initial_balance=account.initial_balance,
            current_balance=account.current_balance,
            server=account.server,
            external_account_id=account.external_account_id,
            sync_status=account.sync_status,
            last_sync_at=account.last_sync_at,
            last_sync_error=account.last_sync_error,
            has_credentials=account.credentials_enc is not None,
            created_at=account.created_at,
        )


__all__ = ["TradingAccountService"]
