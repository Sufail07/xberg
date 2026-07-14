"""Trade enrichment domain service — pure P&L and R-multiple computation.

Kept free of I/O and framework code so it is trivially unit-testable and can be
reused by manual entry, CSV import and broker sync alike. All maths uses
``Decimal`` to preserve monetary precision.

Definitions
-----------
* **Gross P&L** for ``position_size`` units:
  long  → ``(exit - entry) * size``
  short → ``(entry - exit) * size``
* **Net P&L** = gross − commission − swap.
* **Initial risk per unit** = ``|entry - stop_loss|``; total risk = risk/unit × size.
* **R-multiple** = net P&L ÷ total initial risk (None if no stop or zero risk).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from xberg.shared.domain.enums import TradeDirection


@dataclass(slots=True)
class EnrichmentInput:
    direction: TradeDirection
    entry_price: Decimal | None
    exit_price: Decimal | None
    position_size: Decimal
    stop_loss: Decimal | None = None
    commission: Decimal = Decimal("0")
    swap: Decimal = Decimal("0")


@dataclass(slots=True)
class EnrichmentResult:
    gross_pnl: Decimal
    net_pnl: Decimal
    r_multiple: Decimal | None


class TradeEnrichmentService:
    """Computes derived trade metrics (P&L, R-multiple)."""

    @staticmethod
    def gross_pnl(data: EnrichmentInput) -> Decimal:
        if data.entry_price is None or data.exit_price is None:
            return Decimal("0")
        if data.direction == TradeDirection.LONG:
            move = data.exit_price - data.entry_price
        else:
            move = data.entry_price - data.exit_price
        return move * data.position_size

    @classmethod
    def enrich(cls, data: EnrichmentInput) -> EnrichmentResult:
        gross = cls.gross_pnl(data)
        net = gross - data.commission - data.swap
        r_multiple = cls._r_multiple(data, net)
        return EnrichmentResult(gross_pnl=gross, net_pnl=net, r_multiple=r_multiple)

    @staticmethod
    def _r_multiple(data: EnrichmentInput, net_pnl: Decimal) -> Decimal | None:
        if data.entry_price is None or data.stop_loss is None:
            return None
        risk_per_unit = abs(data.entry_price - data.stop_loss)
        total_risk = risk_per_unit * data.position_size
        if total_risk == 0:
            return None
        # Quantise to 4 dp to match the trades.r_multiple column.
        return (net_pnl / total_risk).quantize(Decimal("0.0001"))


__all__ = [
    "EnrichmentInput",
    "EnrichmentResult",
    "TradeEnrichmentService",
]
