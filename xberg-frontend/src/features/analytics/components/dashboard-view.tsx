"use client";

import Link from "next/link";
import type { Route } from "next";
import { LineChart, Upload, Wallet } from "lucide-react";
import { KpiCard } from "@/components/shared/kpi-card";
import { EmptyState } from "@/components/shared/empty-state";
import { PageHeader } from "@/components/shared/page-header";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { formatMoney, formatNumber, formatPercent, formatRatio } from "@/lib/utils/format";
import { usePortfolio } from "@/features/trading-accounts";
import { useEquityCurve, useOverview } from "../hooks";
import { PortfolioSummary } from "@/features/trading-accounts/components";
import { EquityCurveChart } from "./equity-curve-chart";

export function DashboardView() {
  const overview = useOverview();
  const equity = useEquityCurve();
  const portfolio = usePortfolio();

  const hasTrades = (overview.data?.total_trades ?? 0) > 0;
  const hasAccounts = (portfolio.data?.account_count ?? 0) > 0;
  const curve = equity.data;
  const hasCurve = (curve?.points.length ?? 0) > 1;

  return (
    <div>
      <PageHeader title="Dashboard" description="Your performance at a glance." />

      {/* Headline KPIs from the analytics overview. */}
      {overview.isLoading ? (
        <KpiSkeletonRow />
      ) : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <KpiCard
            label="Net P&L"
            value={formatMoney(overview.data?.net_pnl ?? 0)}
            hint={hasTrades ? "all trades" : "no trades yet"}
          />
          <KpiCard
            label="Win Rate"
            value={hasTrades ? formatPercent(overview.data?.win_rate ?? 0) : "—"}
          />
          <KpiCard
            label="Profit Factor"
            value={
              overview.data?.profit_factor != null
                ? formatRatio(overview.data.profit_factor)
                : "—"
            }
          />
          <KpiCard
            label="Total Trades"
            value={formatNumber(overview.data?.total_trades ?? 0)}
          />
        </div>
      )}

      {/* Secondary stats when there's data. */}
      {hasTrades && overview.data && (
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <KpiCard label="Expectancy" value={formatMoney(overview.data.expectancy)} />
          <KpiCard
            label="Avg Win / Loss"
            value={`${formatMoney(overview.data.avg_win)} / ${formatMoney(overview.data.avg_loss)}`}
          />
          <KpiCard
            label="Max Drawdown"
            value={formatPercent(overview.data.max_drawdown_pct)}
          />
          <KpiCard
            label="Current Streak"
            value={formatNumber(overview.data.current_streak)}
            hint={`best +${overview.data.longest_win_streak} / -${overview.data.longest_loss_streak}`}
          />
        </div>
      )}

      {/* Equity curve — grayscale area chart from the analytics endpoint. */}
      {(hasCurve || equity.isLoading) && hasTrades && (
        <section className="mt-8">
          <Card className="p-5">
            <div className="mb-4 flex items-start justify-between">
              <div>
                <h2 className="text-sm font-medium text-muted-foreground">Equity curve</h2>
                {hasCurve && curve && (
                  <p className="mt-1 text-2xl font-semibold tabular-nums">
                    {formatMoney(curve.ending_balance)}
                  </p>
                )}
              </div>
              {hasCurve && curve && (
                <div className="text-right text-xs text-muted-foreground">
                  <div className="tabular-nums">
                    Max DD −{formatPercent(curve.max_drawdown_pct)}
                  </div>
                  <div className="tabular-nums">
                    from {formatMoney(curve.starting_balance)}
                  </div>
                </div>
              )}
            </div>
            {equity.isLoading ? (
              <Skeleton className="h-[260px] w-full" />
            ) : (
              curve && <EquityCurveChart data={curve} />
            )}
          </Card>
        </section>
      )}

      {/* Portfolio snapshot (per-currency, no FX sum). */}
      {hasAccounts && portfolio.data && (
        <section className="mt-8">
          <h2 className="mb-3 text-sm font-medium text-muted-foreground">Portfolio</h2>
          <PortfolioSummary
            totals={portfolio.data.totals_by_currency}
            accountCount={portfolio.data.account_count}
          />
        </section>
      )}

      {/* Onboarding empty state until there's something to show. */}
      {!overview.isLoading && !hasTrades && (
        <div className="mt-6">
          <EmptyState
            icon={LineChart}
            title={hasAccounts ? "No trades yet" : "Connect an account to see live stats"}
            description={
              hasAccounts
                ? "Import a CSV or run a broker sync — your equity curve, calendar and breakdowns populate here."
                : "Add a trading account, then import or sync trades to unlock analytics."
            }
            action={
              <div className="flex gap-2">
                <Button asChild variant={hasAccounts ? "outline" : "default"}>
                  <Link href={"/accounts" as Route}>
                    <Wallet className="h-4 w-4" />
                    {hasAccounts ? "Manage accounts" : "Add account"}
                  </Link>
                </Button>
                {hasAccounts && (
                  <Button asChild>
                    <Link href={"/import" as Route}>
                      <Upload className="h-4 w-4" />
                      Import trades
                    </Link>
                  </Button>
                )}
              </div>
            }
          />
        </div>
      )}
    </div>
  );
}

function KpiSkeletonRow() {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {Array.from({ length: 4 }).map((_, i) => (
        <Card key={i} className="p-4">
          <Skeleton className="h-3 w-20" />
          <Skeleton className="mt-3 h-8 w-24" />
        </Card>
      ))}
    </div>
  );
}
