"""cTrader sync adapter.

cTrader uses OAuth2 — the access token obtained during account connection is
stored in the account credentials and sent as a bearer token. The Open API
exposes deal/position history which the deployment gateway normalises to the
standard JSON contract.
"""

from __future__ import annotations

from typing import Any

from xberg.modules.broker_sync.infrastructure.adapters._http import HttpBrokerAdapter
from xberg.shared.domain.enums import BrokerPlatform


class CTraderAdapter(HttpBrokerAdapter):
    """Adapter for cTrader accounts (OAuth2 bearer)."""

    platform = BrokerPlatform.CTRADER
    required_keys = ("access_token", "account_id")

    def base_url(self, credentials: dict[str, Any]) -> str:
        return credentials.get("api_url", "https://openapi.ctrader.com")

    def auth_headers(self, credentials: dict[str, Any]) -> dict[str, str]:
        return {"Authorization": f"Bearer {credentials['access_token']}"}

    def history_path(self, cursor: dict[str, Any]) -> str:
        return "/ctrader/history"


__all__ = ["CTraderAdapter"]
