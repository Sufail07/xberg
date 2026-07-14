"""Subscription & billing models — plans, subscriptions and invoices.

Mirrors Stripe's model: a :class:`Plan` maps a :class:`PlanTier` to a Stripe
price and feature limits (accounts, strategies, communities, backtests). A
:class:`Subscription` is the user's current billing state synced from Stripe; a
:class:`Invoice` records each billing event for history and receipts.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import Any

from sqlalchemy import ForeignKey, Index, Integer, Numeric, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from xberg.shared.domain.enums import PlanTier
from xberg.shared.infrastructure import AuditMixin, Base, TimestampMixin, UUIDPrimaryKeyMixin
from xberg.shared.infrastructure.columns import pg_enum, plan_tier_enum


class SubscriptionStatus(StrEnum):
    """Billing status, aligned with Stripe subscription statuses."""

    TRIALING = "trialing"
    ACTIVE = "active"
    PAST_DUE = "past_due"
    CANCELED = "canceled"
    INCOMPLETE = "incomplete"
    UNPAID = "unpaid"


class InvoiceStatus(StrEnum):
    """Status of a billing invoice."""

    DRAFT = "draft"
    OPEN = "open"
    PAID = "paid"
    VOID = "void"
    UNCOLLECTIBLE = "uncollectible"


subscription_status_enum = pg_enum(SubscriptionStatus, "subscription_status")
invoice_status_enum = pg_enum(InvoiceStatus, "invoice_status")

# Sentinel for "unlimited" feature limits.
UNLIMITED = -1


class Plan(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A purchasable plan with feature limits and a Stripe price mapping."""

    __tablename__ = "plans"

    tier: Mapped[PlanTier] = mapped_column(plan_tier_enum, unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1024), default=None)

    price_monthly: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=Decimal("0"), server_default="0", nullable=False
    )
    currency: Mapped[str] = mapped_column(String(3), default="USD", server_default="USD")
    stripe_price_id: Mapped[str | None] = mapped_column(String(128), default=None)

    # Feature limits (-1 == unlimited).
    max_accounts: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    max_strategies: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    max_communities: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    max_backtests: Mapped[int] = mapped_column(Integer, default=1, server_default="1")

    is_active: Mapped[bool] = mapped_column(
        default=True, server_default=text("true"), nullable=False
    )
    features: Mapped[dict[str, Any]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb"), nullable=False
    )


class Subscription(UUIDPrimaryKeyMixin, AuditMixin, Base):
    """A user's current subscription state (synced from Stripe)."""

    __tablename__ = "subscriptions"
    __table_args__ = (
        Index("ix_subscriptions_user_id", "user_id", unique=True),
        Index("ix_subscriptions_stripe_customer", "stripe_customer_id"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    plan_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("plans.id", ondelete="SET NULL"), default=None
    )
    tier: Mapped[PlanTier] = mapped_column(
        plan_tier_enum, default=PlanTier.FREE, server_default=PlanTier.FREE.value, nullable=False
    )
    status: Mapped[SubscriptionStatus] = mapped_column(
        subscription_status_enum,
        default=SubscriptionStatus.ACTIVE,
        server_default=SubscriptionStatus.ACTIVE.value,
        nullable=False,
    )

    stripe_customer_id: Mapped[str | None] = mapped_column(String(128), default=None)
    stripe_subscription_id: Mapped[str | None] = mapped_column(String(128), default=None)
    payment_provider: Mapped[str] = mapped_column(
        String(32), default="stripe", server_default="stripe"
    )

    trial_ends_at: Mapped[datetime | None] = mapped_column(default=None)
    current_period_start: Mapped[datetime | None] = mapped_column(default=None)
    current_period_end: Mapped[datetime | None] = mapped_column(default=None)
    cancel_at_period_end: Mapped[bool] = mapped_column(
        default=False, server_default=text("false"), nullable=False
    )
    canceled_at: Mapped[datetime | None] = mapped_column(default=None)

    invoices: Mapped[list[Invoice]] = relationship(
        back_populates="subscription", cascade="all, delete-orphan", passive_deletes=True
    )


class Invoice(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A billing invoice/receipt for a subscription period."""

    __tablename__ = "invoices"
    __table_args__ = (
        Index("ix_invoices_subscription_id", "subscription_id"),
        Index("ix_invoices_user_id", "user_id"),
    )

    subscription_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("subscriptions.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    stripe_invoice_id: Mapped[str | None] = mapped_column(
        String(128), unique=True, default=None
    )
    amount_due: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=Decimal("0"), server_default="0", nullable=False
    )
    amount_paid: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=Decimal("0"), server_default="0", nullable=False
    )
    currency: Mapped[str] = mapped_column(String(3), default="USD", server_default="USD")
    status: Mapped[InvoiceStatus] = mapped_column(
        invoice_status_enum,
        default=InvoiceStatus.DRAFT,
        server_default=InvoiceStatus.DRAFT.value,
        nullable=False,
    )
    hosted_invoice_url: Mapped[str | None] = mapped_column(String(1024), default=None)
    issued_at: Mapped[datetime | None] = mapped_column(default=None)
    paid_at: Mapped[datetime | None] = mapped_column(default=None)

    subscription: Mapped[Subscription] = relationship(back_populates="invoices")


__all__ = [
    "UNLIMITED",
    "Invoice",
    "InvoiceStatus",
    "Plan",
    "Subscription",
    "SubscriptionStatus",
    "invoice_status_enum",
    "subscription_status_enum",
]
