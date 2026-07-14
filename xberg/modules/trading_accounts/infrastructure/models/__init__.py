"""Trading account model — a broker connection or manual book.

Every trade belongs to exactly one trading account. Broker credentials are stored
in an :class:`EncryptedJSON` column so passwords / API keys are encrypted at rest.
Balances use ``Numeric`` to avoid floating-point drift in P&L.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from xberg.shared.domain.enums import AccountType, BrokerPlatform, Currency, SyncStatus
from xberg.shared.infrastructure import AuditMixin, Base, EncryptedJSON, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import (
    account_type_enum,
    broker_platform_enum,
    currency_enum,
    sync_status_enum,
)


class TradingAccount(UUIDPrimaryKeyMixin, AuditMixin, Base):
    """A user's broker connection (auto-sync) or self-managed book (manual/CSV)."""

    __tablename__ = "trading_accounts"
    __table_args__ = (
        Index("ix_trading_accounts_user_id", "user_id"),
        Index("ix_trading_accounts_platform", "platform"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    platform: Mapped[BrokerPlatform] = mapped_column(broker_platform_enum, nullable=False)
    account_type: Mapped[AccountType] = mapped_column(
        account_type_enum,
        default=AccountType.LIVE,
        server_default=AccountType.LIVE.value,
        nullable=False,
    )
    currency: Mapped[Currency] = mapped_column(
        currency_enum, default=Currency.USD, server_default=Currency.USD.value, nullable=False
    )

    initial_balance: Mapped[Decimal] = mapped_column(
        default=Decimal("0"), server_default=text("0"), nullable=False
    )
    current_balance: Mapped[Decimal] = mapped_column(
        default=Decimal("0"), server_default=text("0"), nullable=False
    )

    # Broker-native identifiers used for sync + dedup.
    external_account_id: Mapped[str | None] = mapped_column(String(128), default=None)
    server: Mapped[str | None] = mapped_column(String(128), default=None)

    # Encrypted broker credentials (login/password/api key/etc.). Never plaintext.
    credentials_enc: Mapped[dict[str, Any] | None] = mapped_column(EncryptedJSON, default=None)

    sync_status: Mapped[SyncStatus] = mapped_column(
        sync_status_enum,
        default=SyncStatus.PENDING,
        server_default=SyncStatus.PENDING.value,
        nullable=False,
    )
    last_sync_at: Mapped[datetime | None] = mapped_column(default=None)
    last_sync_error: Mapped[str | None] = mapped_column(String(1024), default=None)

    @property
    def is_manual(self) -> bool:
        return self.platform == BrokerPlatform.MANUAL


__all__ = ["TradingAccount"]
