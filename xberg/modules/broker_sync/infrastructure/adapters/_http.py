"""Shared HTTP broker-adapter base.

Real HTTP plumbing (auth header assembly, request execution, error translation)
common to the REST-style broker integrations. Concrete adapters supply the base
URL, auth scheme and response parsing. The HTTP client is injectable so adapters
can be unit-tested with a stub transport.

Broker endpoint paths and response shapes are configured per deployment against
the broker's gateway/API; the parsing here targets a documented JSON contract of
``{"trades": [...], "balance": ...}`` which the deployment's gateway conforms to.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any

import httpx

from xberg.modules.broker_sync.domain.exceptions import (
    BrokerUnavailableError,
    MissingCredentialsError,
)
from xberg.modules.broker_sync.domain.services import (
    BrokerAdapter,
    BrokerFetchResult,
    BrokerTrade,
)
from xberg.shared.domain.enums import TradeDirection

_TIMEOUT = 20.0


class HttpBrokerAdapter(BrokerAdapter):
    """Base class for REST broker adapters returning the standard JSON contract."""

    #: Required credential keys; enforced before any network call.
    required_keys: tuple[str, ...] = ()

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client

    def _require(self, credentials: dict[str, Any]) -> None:
        missing = [k for k in self.required_keys if not credentials.get(k)]
        if missing:
            raise MissingCredentialsError(
                f"Missing credentials for {self.platform.value}: {', '.join(missing)}"
            )

    def base_url(self, credentials: dict[str, Any]) -> str:  # pragma: no cover - overridden
        raise NotImplementedError

    def auth_headers(self, credentials: dict[str, Any]) -> dict[str, str]:
        return {}

    def history_path(self, cursor: dict[str, Any]) -> str:
        return "/history"

    async def fetch_trades(
        self, credentials: dict[str, Any], cursor: dict[str, Any]
    ) -> BrokerFetchResult:
        self._require(credentials)
        owns = self._client is None
        client = self._client or httpx.AsyncClient(timeout=_TIMEOUT)
        try:
            resp = await client.get(
                f"{self.base_url(credentials).rstrip('/')}{self.history_path(cursor)}",
                headers=self.auth_headers(credentials),
                params={"since": cursor.get("since", "")},
            )
            if resp.status_code == 401:
                raise BrokerUnavailableError("Broker authentication failed.")
            if resp.status_code >= 400:
                raise BrokerUnavailableError(
                    f"Broker returned status {resp.status_code}."
                )
            payload = resp.json()
        except httpx.HTTPError as exc:
            raise BrokerUnavailableError(f"Broker request failed: {exc}") from exc
        finally:
            if owns:
                await client.aclose()

        return self.parse(payload, cursor)

    def parse(self, payload: dict[str, Any], cursor: dict[str, Any]) -> BrokerFetchResult:
        """Map the standard ``{trades, balance}`` JSON contract to a fetch result."""
        trades = [self._parse_trade(t) for t in payload.get("trades", [])]
        trades = [t for t in trades if t is not None]
        new_cursor = dict(cursor)
        # Advance the watermark to the latest exit/entry time seen.
        latest = max(
            (t.exit_time or t.entry_time for t in trades if (t.exit_time or t.entry_time)),
            default=None,
        )
        if latest is not None:
            new_cursor["since"] = latest.isoformat()
        return BrokerFetchResult(
            trades=trades,  # type: ignore[arg-type]
            cursor=new_cursor,
            balance=_dec(payload.get("balance")),
        )

    @staticmethod
    def _parse_trade(raw: dict[str, Any]) -> BrokerTrade | None:
        try:
            direction = _direction(str(raw.get("direction", raw.get("side", ""))))
            return BrokerTrade(
                external_trade_id=str(raw["id"]),
                symbol=str(raw["symbol"]).upper(),
                direction=direction,
                position_size=_dec(raw.get("size") or raw.get("volume")) or Decimal("0"),
                entry_price=_dec(raw.get("entry_price") or raw.get("open_price")),
                exit_price=_dec(raw.get("exit_price") or raw.get("close_price")),
                entry_time=_dt(raw.get("entry_time") or raw.get("open_time")),
                exit_time=_dt(raw.get("exit_time") or raw.get("close_time")),
                stop_loss=_dec(raw.get("stop_loss")),
                take_profit=_dec(raw.get("take_profit")),
                commission=_dec(raw.get("commission")) or Decimal("0"),
                swap=_dec(raw.get("swap")) or Decimal("0"),
                pnl=_dec(raw.get("pnl") or raw.get("profit")),
            )
        except (KeyError, ValueError, InvalidOperation):
            return None


def _direction(value: str) -> TradeDirection:
    token = "".join(ch for ch in value.lower() if ch.isalnum())
    if token in {"buy", "long", "b", "0"}:
        return TradeDirection.LONG
    if token in {"sell", "short", "s", "1"}:
        return TradeDirection.SHORT
    raise ValueError(f"Unknown direction: {value!r}")


def _dec(value: Any) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None


def _dt(value: Any) -> datetime | None:
    if not value:
        return None
    if isinstance(value, int | float):
        return datetime.fromtimestamp(value)
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


__all__ = ["HttpBrokerAdapter"]
