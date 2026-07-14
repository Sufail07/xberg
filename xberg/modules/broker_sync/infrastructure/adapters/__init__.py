"""Broker adapter registry.

Maps each :class:`BrokerPlatform` to its adapter instance. The sync service looks
up an adapter by platform; unknown/unsupported platforms raise
:class:`UnsupportedBrokerError`.
"""

from __future__ import annotations

from xberg.modules.broker_sync.domain.exceptions import UnsupportedBrokerError
from xberg.modules.broker_sync.domain.services import BrokerAdapter
from xberg.modules.broker_sync.infrastructure.adapters.ctrader import CTraderAdapter
from xberg.modules.broker_sync.infrastructure.adapters.manual import ManualAdapter
from xberg.modules.broker_sync.infrastructure.adapters.mt5 import Mt5Adapter
from xberg.modules.broker_sync.infrastructure.adapters.tradelocker import TradeLockerAdapter
from xberg.shared.domain.enums import BrokerPlatform

_REGISTRY: dict[BrokerPlatform, BrokerAdapter] = {
    BrokerPlatform.MANUAL: ManualAdapter(),
    BrokerPlatform.MT5: Mt5Adapter(),
    BrokerPlatform.CTRADER: CTraderAdapter(),
    BrokerPlatform.TRADELOCKER: TradeLockerAdapter(),
}


def get_adapter(platform: BrokerPlatform) -> BrokerAdapter:
    """Return the adapter for a platform or raise if unsupported."""
    adapter = _REGISTRY.get(platform)
    if adapter is None:
        raise UnsupportedBrokerError(f"No sync adapter for platform '{platform.value}'.")
    return adapter


def supported_platforms() -> list[BrokerPlatform]:
    return list(_REGISTRY.keys())


__all__ = ["get_adapter", "supported_platforms"]
