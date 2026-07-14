"""Central ORM model registry.

Importing this module imports **every** SQLAlchemy model so that
``Base.metadata`` is fully populated. Alembic's ``env.py`` and test database
setup import from here to guarantee no table is missed by autogenerate.

Only import side effects matter here; models are re-exported for convenience.
"""

from __future__ import annotations

from xberg.shared.infrastructure import Base

# --- Auth & identity --------------------------------------------------------
from xberg.modules.users.infrastructure.models import User
from xberg.modules.auth.infrastructure.models import (
    EmailVerificationToken,
    OAuthAccount,
    PasswordResetToken,
    Permission,
    RefreshToken,
    Role,
    UserSession,
)
from xberg.modules.settings.infrastructure.models import UserSettings

# --- Trading core -----------------------------------------------------------
from xberg.modules.trading_accounts.infrastructure.models import TradingAccount
from xberg.modules.trades.infrastructure.models import Trade
from xberg.modules.strategies.infrastructure.models import Strategy
from xberg.modules.journal.infrastructure.models import (
    JournalEntry,
    Tag,
    TradeTag,
)

# --- Analytics & ingestion --------------------------------------------------
from xberg.modules.analytics.infrastructure.models import AnalyticsSnapshot
from xberg.modules.csv_import.infrastructure.models import (
    ImportBatch,
    ImportRow,
)
from xberg.modules.broker_sync.infrastructure.models import (
    BrokerConnection,
    SyncJob,
)

# --- Backtesting ------------------------------------------------------------
from xberg.modules.backtesting.infrastructure.models import (
    BacktestSession,
    BacktestTrade,
)

# --- Community --------------------------------------------------------------
from xberg.modules.communities.infrastructure.models import (
    Community,
    CommunityInvite,
    CommunityMember,
)

# --- Billing ----------------------------------------------------------------
from xberg.modules.subscriptions.infrastructure.models import (
    Invoice,
    Plan,
    Subscription,
)

# --- Cross-cutting product areas -------------------------------------------
from xberg.modules.calendar.infrastructure.models import EconomicEvent
from xberg.modules.notifications.infrastructure.models import Notification
from xberg.modules.ai.infrastructure.models import AIInsight
from xberg.modules.reports.infrastructure.models import GeneratedReport
from xberg.modules.admin.infrastructure.models import AuditLog, FeatureFlag

__all__ = [
    "AIInsight",
    "AnalyticsSnapshot",
    "AuditLog",
    "BacktestSession",
    "BacktestTrade",
    "Base",
    "BrokerConnection",
    "Community",
    "CommunityInvite",
    "CommunityMember",
    "EconomicEvent",
    "EmailVerificationToken",
    "FeatureFlag",
    "GeneratedReport",
    "ImportBatch",
    "ImportRow",
    "Invoice",
    "JournalEntry",
    "Notification",
    "OAuthAccount",
    "PasswordResetToken",
    "Permission",
    "Plan",
    "RefreshToken",
    "Role",
    "Strategy",
    "Subscription",
    "SyncJob",
    "Tag",
    "Trade",
    "TradeTag",
    "TradingAccount",
    "User",
    "UserSession",
    "UserSettings",
]
