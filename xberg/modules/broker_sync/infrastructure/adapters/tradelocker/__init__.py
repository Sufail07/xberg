"""TradeLocker sync adapter.

TradeLocker authenticates with email, password and server, exchanging them for a
session token. This adapter sends the stored credentials to the deployment
gateway, which manages the TradeLocker session and returns the standard JSON
history contract.
"""

from __future__ import annotations

from typing import Any

from xberg.modules.broker_sync.infrastructure.adapters._http import HttpBrokerAdapter
from xberg.shared.domain.enums import BrokerPlatform


class TradeLockerAdapter(HttpBrokerAdapter):
    """Adapter for TradeLocker accounts."""

    platform = BrokerPlatform.TRADELOCKER
    required_keys = ("email", "password", "server")

    def base_url(self, credentials: dict[str, Any]) -> str:
        return credentials.get("api_url", "https://api.tradelocker.com")

    def auth_headers(self, credentials: dict[str, Any]) -> dict[str, str]:
        return {
            "X-TL-Email": str(credentials["email"]),
            "X-TL-Password": str(credentials["password"]),
            "X-TL-Server": str(credentials["server"]),
        }

    def history_path(self, cursor: dict[str, Any]) -> str:
        return "/tradelocker/history"


__all__ = ["TradeLockerAdapter"]
