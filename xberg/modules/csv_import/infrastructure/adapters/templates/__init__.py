"""Broker CSV templates and canonical field synonyms.

The parser maps arbitrary broker column headers onto a fixed set of canonical
trade fields. Auto-detection works off a synonym table (case/space/underscore
insensitive); named broker templates provide explicit header→field maps for the
brokers TradesPad/Xberg officially supports where auto-detection is ambiguous.
"""

from __future__ import annotations

from dataclasses import dataclass

# Canonical trade fields the importer understands.
CANONICAL_FIELDS = (
    "symbol",
    "direction",
    "entry_price",
    "exit_price",
    "entry_time",
    "exit_time",
    "position_size",
    "stop_loss",
    "take_profit",
    "commission",
    "swap",
    "pnl",
    "external_trade_id",
)

REQUIRED_FIELDS = ("symbol", "direction", "position_size")

# Header synonyms → canonical field. Keys are normalised (lower, no spaces/_/-).
_SYNONYMS: dict[str, str] = {
    # symbol
    "symbol": "symbol",
    "instrument": "symbol",
    "ticker": "symbol",
    "market": "symbol",
    "contract": "symbol",
    "pair": "symbol",
    # direction
    "direction": "direction",
    "side": "direction",
    "type": "direction",
    "buysell": "direction",
    "action": "direction",
    "longshort": "direction",
    # prices
    "entryprice": "entry_price",
    "openprice": "entry_price",
    "priceopen": "entry_price",
    "avgentryprice": "entry_price",
    "fillprice": "entry_price",
    "exitprice": "exit_price",
    "closeprice": "exit_price",
    "priceclose": "exit_price",
    "avgexitprice": "exit_price",
    # times
    "entrytime": "entry_time",
    "opentime": "entry_time",
    "opendate": "entry_time",
    "boughttimestamp": "entry_time",
    "datetime": "entry_time",
    "exittime": "exit_time",
    "closetime": "exit_time",
    "closedate": "exit_time",
    "soldtimestamp": "exit_time",
    # size
    "positionsize": "position_size",
    "size": "position_size",
    "quantity": "position_size",
    "qty": "position_size",
    "volume": "position_size",
    "lots": "position_size",
    "contracts": "position_size",
    "shares": "position_size",
    # risk
    "stoploss": "stop_loss",
    "sl": "stop_loss",
    "stop": "stop_loss",
    "takeprofit": "take_profit",
    "tp": "take_profit",
    "target": "take_profit",
    # costs
    "commission": "commission",
    "commissions": "commission",
    "fee": "commission",
    "fees": "commission",
    "swap": "swap",
    "rollover": "swap",
    # pnl
    "pnl": "pnl",
    "profit": "pnl",
    "netpnl": "pnl",
    "realizedpnl": "pnl",
    "gainloss": "pnl",
    "profitloss": "pnl",
    "pl": "pnl",
    # id
    "id": "external_trade_id",
    "tradeid": "external_trade_id",
    "orderid": "external_trade_id",
    "ticket": "external_trade_id",
    "positionid": "external_trade_id",
    "dealid": "external_trade_id",
}


@dataclass(frozen=True, slots=True)
class BrokerTemplate:
    """A named broker template with an explicit header→canonical map."""

    key: str
    label: str
    header_map: dict[str, str]  # normalised header → canonical field


# Explicit templates for officially-supported brokers. Header keys are normalised.
_TEMPLATES: dict[str, BrokerTemplate] = {
    "generic": BrokerTemplate(key="generic", label="Generic / Auto-detect", header_map={}),
    "tradovate": BrokerTemplate(
        key="tradovate",
        label="Tradovate",
        header_map={
            "symbol": "symbol",
            "bought": "position_size",
            "boughttimestamp": "entry_time",
            "soldtimestamp": "exit_time",
            "pnl": "pnl",
            "buyprice": "entry_price",
            "sellprice": "exit_price",
        },
    ),
    "ninjatrader": BrokerTemplate(
        key="ninjatrader",
        label="NinjaTrader",
        header_map={
            "instrument": "symbol",
            "marketposition": "direction",
            "quantity": "position_size",
            "entryprice": "entry_price",
            "exitprice": "exit_price",
            "entrytime": "entry_time",
            "exittime": "exit_time",
            "profit": "pnl",
            "commission": "commission",
        },
    ),
    "mt5": BrokerTemplate(
        key="mt5",
        label="MetaTrader 5",
        header_map={
            "symbol": "symbol",
            "type": "direction",
            "volume": "position_size",
            "price": "entry_price",
            "sl": "stop_loss",
            "tp": "take_profit",
            "profit": "pnl",
            "commission": "commission",
            "swap": "swap",
            "time": "entry_time",
            "ticket": "external_trade_id",
        },
    ),
}


def normalize_header(header: str) -> str:
    """Normalise a header for synonym/template lookup."""
    return "".join(ch for ch in header.lower() if ch.isalnum())


def synonym_for(header: str) -> str | None:
    """Return the canonical field for a header via the synonym table, if any."""
    return _SYNONYMS.get(normalize_header(header))


def get_template(key: str | None) -> BrokerTemplate:
    """Return a broker template by key (defaults to the generic template)."""
    return _TEMPLATES.get(key or "generic", _TEMPLATES["generic"])


def list_templates() -> list[BrokerTemplate]:
    return list(_TEMPLATES.values())


__all__ = [
    "CANONICAL_FIELDS",
    "REQUIRED_FIELDS",
    "BrokerTemplate",
    "get_template",
    "list_templates",
    "normalize_header",
    "synonym_for",
]
