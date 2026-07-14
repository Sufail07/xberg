"use client";

import { formatMoney } from "@/lib/utils/format";
import { KpiCard } from "@/components/shared/kpi-card";
import type { CurrencyTotal } from "../types";

/**
 * Per-currency portfolio totals. We intentionally DO NOT sum across currencies
 * (the backend doesn't FX-convert), so each currency gets its own tile.
 */
export function PortfolioSummary({
  totals,
  accountCount,
}: {
  totals: CurrencyTotal[];
  accountCount: number;
}) {
  if (totals.length === 0) {
    return (
      <KpiCard
        label="Accounts"
        value={accountCount}
        hint="No balances to total yet"
      />
    );
  }

  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
      {totals.map((t) => {
        const pnlPct =
          t.initial_balance > 0 ? (t.pnl / t.initial_balance) * 100 : null;
        return (
          <KpiCard
            key={t.currency}
            label={`Balance · ${t.currency}`}
            value={formatMoney(t.current_balance, t.currency)}
            delta={pnlPct}
            hint={`P&L ${formatMoney(t.pnl, t.currency, { signed: true })}`}
          />
        );
      })}
    </div>
  );
}
