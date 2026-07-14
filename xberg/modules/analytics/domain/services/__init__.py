"""Pure analytics calculators — equity curve, drawdown and streaks.

These operate on an ordered series of realised trade P&L values and carry no I/O
or framework dependencies, so the numerically-important logic is trivially
unit-tested. All monetary maths uses ``Decimal``; ratios are returned as floats
suited to JSON/charting.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal


@dataclass(slots=True)
class PnlPoint:
    """A single realised trade's contribution to the equity curve."""

    timestamp: datetime
    pnl: Decimal


@dataclass(slots=True)
class EquityPoint:
    timestamp: datetime
    equity: Decimal
    drawdown: Decimal  # absolute distance below running peak (<= 0)
    drawdown_pct: float


@dataclass(slots=True)
class DrawdownSummary:
    max_drawdown: Decimal  # largest peak-to-trough decline (absolute, >= 0)
    max_drawdown_pct: float
    longest_drawdown_seconds: float
    current_drawdown: Decimal


@dataclass(slots=True)
class StreakSummary:
    current_streak: int  # +ve = winning run, -ve = losing run
    longest_win_streak: int
    longest_loss_streak: int


@dataclass(slots=True)
class EquityCurveResult:
    starting_balance: Decimal
    ending_balance: Decimal
    points: list[EquityPoint] = field(default_factory=list)
    drawdown: DrawdownSummary | None = None


class EquityCurveCalculator:
    """Builds a cumulative equity curve and drawdown summary from P&L points."""

    @staticmethod
    def build(points: list[PnlPoint], starting_balance: Decimal) -> EquityCurveResult:
        equity = starting_balance
        peak = starting_balance
        max_dd = Decimal("0")
        max_dd_pct = 0.0

        # Longest drawdown = longest time spent below a prior peak.
        longest_dd_seconds = 0.0
        dd_start: datetime | None = None

        curve: list[EquityPoint] = []
        for p in points:
            equity += p.pnl
            if equity >= peak:
                # New high-water mark closes any open drawdown period.
                if dd_start is not None:
                    longest_dd_seconds = max(
                        longest_dd_seconds, (p.timestamp - dd_start).total_seconds()
                    )
                    dd_start = None
                peak = equity
            elif dd_start is None:
                dd_start = p.timestamp

            drawdown = equity - peak  # <= 0
            dd_pct = float(drawdown / peak * 100) if peak != 0 else 0.0
            if -drawdown > max_dd:
                max_dd = -drawdown
                max_dd_pct = -dd_pct
            curve.append(
                EquityPoint(
                    timestamp=p.timestamp,
                    equity=equity,
                    drawdown=drawdown,
                    drawdown_pct=round(dd_pct, 4),
                )
            )

        # Close a still-open drawdown at the last point.
        if dd_start is not None and points:
            longest_dd_seconds = max(
                longest_dd_seconds, (points[-1].timestamp - dd_start).total_seconds()
            )

        current_dd = equity - peak
        summary = DrawdownSummary(
            max_drawdown=max_dd,
            max_drawdown_pct=round(max_dd_pct, 4),
            longest_drawdown_seconds=longest_dd_seconds,
            current_drawdown=-current_dd if current_dd < 0 else Decimal("0"),
        )
        return EquityCurveResult(
            starting_balance=starting_balance,
            ending_balance=equity,
            points=curve,
            drawdown=summary,
        )


class StreakCalculator:
    """Computes current and longest win/loss streaks from ordered P&L."""

    @staticmethod
    def compute(pnls: list[Decimal]) -> StreakSummary:
        current = 0
        longest_win = 0
        longest_loss = 0
        for pnl in pnls:
            if pnl > 0:
                current = current + 1 if current > 0 else 1
                longest_win = max(longest_win, current)
            elif pnl < 0:
                current = current - 1 if current < 0 else -1
                longest_loss = max(longest_loss, -current)
            else:
                current = 0  # break-even resets the streak
        return StreakSummary(
            current_streak=current,
            longest_win_streak=longest_win,
            longest_loss_streak=longest_loss,
        )


__all__ = [
    "DrawdownSummary",
    "EquityCurveCalculator",
    "EquityCurveResult",
    "EquityPoint",
    "PnlPoint",
    "StreakCalculator",
    "StreakSummary",
]
