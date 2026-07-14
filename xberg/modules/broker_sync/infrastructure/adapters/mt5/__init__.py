"""MetaTrader 5 sync adapter.

MT5 uses credential-based auth (login, password, server). This adapter targets a
deployment-side MT5 gateway that exposes the standard JSON history contract; the
gateway bridges the MetaTrader protocol. Investor (read-only) passwords are
recommended — the sync engine only ever reads.
"""

from __future__ import annotations

from typing import Any

from xberg.modules.broker_sync.infrastructure.adapters._http import HttpBrokerAdapter
from xberg.shared.domain.enums import BrokerPlatform


class Mt5Adapter(HttpBrokerAdapter):
    """Adapter for MetaTrader 5 accounts."""

    platform = BrokerPlatform.MT5
    required_keys = ("login", "password", "server")

    def base_url(self, credentials: dict[str, Any]) -> str:
        # The gateway base URL may be supplied per-account or defaulted by ops.
        return credentials.get("gateway_url", "http://mt5-gateway:8080")

    def auth_headers(self, credentials: dict[str, Any]) -> dict[str, str]:
        return {
            "X-MT5-Login": str(credentials["login"]),
            "X-MT5-Password": str(credentials["password"]),
            "X-MT5-Server": str(credentials["server"]),
        }

    def history_path(self, cursor: dict[str, Any]) -> str:
        return "/mt5/history"


__all__ = ["Mt5Adapter"]
