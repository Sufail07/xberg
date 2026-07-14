"use client";

import { KpiCard } from "@/components/shared/kpi-card";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { formatMoney, formatPercent, formatRatio } from "@/lib/utils/format";
import type { TradeStats } from "../types";

export function TradeStatsRow({
  stats,
  isLoading,
}: {
  stats?: TradeStats;
  isLoading: boolean;
}) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <Card key={i} className="p-4">
            <Skeleton className="h-3 w-16" />
            <Skeleton className="mt-3 h-7 w-20" />
          </Card>
        ))}
      </div>
    );
  }
  if (!stats) return null;

  return (
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
      <KpiCard label="Net P&L" value={formatMoney(stats.net_pnl)} hint={`${stats.total} trades`} />
      <KpiCard
        label="Win Rate"
        value={stats.total ? formatPercent(stats.win_rate) : "—"}
        hint={`${stats.wins}W · ${stats.losses}L`}
      />
      <KpiCard
        label="Profit Factor"
        value={stats.profit_factor != null ? formatRatio(stats.profit_factor) : "—"}
      />
      <KpiCard label="Expectancy" value={formatMoney(stats.expectancy)} hint="per trade" />
    </div>
  );
}
