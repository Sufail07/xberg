"""Reusable SQLAlchemy ``Enum`` column types.

Postgres native enums must be created exactly once. Defining a single ``Enum``
type instance per domain enum here — and importing it wherever a column needs it
— guarantees Alembic and ``create_all`` emit one ``CREATE TYPE`` per enum, even
when several tables reference the same enum (e.g. ``TradeDirection`` on both
``trades`` and ``backtest_trades``).
"""

from __future__ import annotations

from enum import Enum as PyEnum

from sqlalchemy import Enum as SAEnum

from xberg.shared.domain.enums import (
    AccountType,
    BrokerPlatform,
    Currency,
    PlanTier,
    SyncStatus,
    TradeDirection,
    TradeSource,
    TradeStatus,
)


def pg_enum(enum_cls: type[PyEnum], name: str) -> SAEnum:
    """Build a native Postgres enum that stores the members' string values.

    Reused by modules that define their own local enums (e.g. import status) so
    every enum column follows the same value-based storage convention.
    """
    return SAEnum(
        enum_cls,
        name=name,
        values_callable=lambda e: [member.value for member in e],
        native_enum=True,
        validate_strings=True,
    )


# Backwards-friendly private alias used within this module.
_pg_enum = pg_enum

plan_tier_enum = _pg_enum(PlanTier, "plan_tier")
currency_enum = _pg_enum(Currency, "currency")
trade_direction_enum = _pg_enum(TradeDirection, "trade_direction")
trade_status_enum = _pg_enum(TradeStatus, "trade_status")
trade_source_enum = _pg_enum(TradeSource, "trade_source")
broker_platform_enum = _pg_enum(BrokerPlatform, "broker_platform")
account_type_enum = _pg_enum(AccountType, "account_type")
sync_status_enum = _pg_enum(SyncStatus, "sync_status")


__all__ = [
    "account_type_enum",
    "broker_platform_enum",
    "currency_enum",
    "pg_enum",
    "plan_tier_enum",
    "sync_status_enum",
    "trade_direction_enum",
    "trade_source_enum",
    "trade_status_enum",
]
