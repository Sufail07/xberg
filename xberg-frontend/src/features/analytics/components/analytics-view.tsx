"use client";

import { useState } from "react";
import { BarChart3 } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { QueryBoundary } from "@/components/shared/query-boundary";
import { EmptyState } from "@/components/shared/empty-state";
import { KpiCard } from "@/components/shared/kpi-card";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { formatMoney, formatPercent, formatRatio } from "@/lib/utils/format";
import {
  useByInstrument,
  useByStrategy,
  useCalendar,
  useEquityCurve,
  useHeatmap,
  useOverview,
} from "../hooks";
import type { AnalyticsFilter } from "../types";
import { AnalyticsFilterBar } from "./analytics-filter-bar";
import { PerformanceCard } from "./performance-card";
import { RadarCard } from "./radar-card";
import { PerformanceHeatmap } from "./performance-heatmap";
import { BreakdownTable } from "./breakdown-table";
import { PnlCalendar } from "./pnl-calendar";

function Section({
  title,
  action,
  children,
  className,
}: {
  title: string;
  action?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <Card className={className ? `p-5 ${className}` : "p-5"}>
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-sm font-medium text-muted-foreground">{title}</h2>
        {action}
      </div>
      {children}
    </Card>
  );
}

export function AnalyticsView() {
  const [filter, setFilter] = useState<AnalyticsFilter>({});

  const overview = useOverview(filter);
  const equity = useEquityCurve(filter);
  const heatmap = useHeatmap(filter);
  const calendar = useCalendar(filter);
  const byInstrument = useByInstrument(filter);
  const byStrategy = useByStrategy(filter);

  const hasTrades = (overview.data?.total_trades ?? 0) > 0;

  function patch(p: Partial<AnalyticsFilter>) {
    setFilter((f) => ({ ...f, ...p }));
  }

  return (
    <div className="space-y-5">
      <PageHeader title="Analytics" description="Performance across time, sessions and instruments." />

      <AnalyticsFilterBar filter={filter} onChange={patch} onReset={() => setFilter({})} />

      {!overview.isLoading && !hasTrades ? (
        <EmptyState
          icon={BarChart3}
          title="No analytics yet"
          description="Import or sync trades to unlock equity curves, radar, heatmaps and breakdowns."
        />
      ) : (
        <>
          {/* Top row: high-level KPI cards */}
          <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
            <KpiCard
              label="Net P&L"
              value={formatMoney(overview.data?.net_pnl ?? 0)}
              loading={overview.isLoading}
            />
            <KpiCard
              label="Win Rate"
              value={formatPercent(overview.data?.win_rate ?? 0)}
              loading={overview.isLoading}
              hint={`${overview.data?.wins ?? 0}W · ${overview.data?.losses ?? 0}L`}
            />
            <KpiCard
              label="Profit Factor"
              value={
                overview.data?.profit_factor != null
                  ? formatRatio(overview.data.profit_factor)
                  : "—"
              }
              loading={overview.isLoading}
            />
            <KpiCard
              label="Max Drawdown"
              value={formatPercent(overview.data?.max_drawdown_pct ?? 0)}
              loading={overview.isLoading}
            />
          </div>

          {/* Main cockpit: left ~35% (performance + breakdowns), right ~65% (calendar) */}
          <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
            {/* Left column */}
            <div className="space-y-5 lg:col-span-5 xl:col-span-4">
              <PerformanceCard
                curve={equity.data}
                isLoading={equity.isLoading}
                isError={equity.isError}
                error={equity.error}
                onRetry={() => equity.refetch()}
              />

              <RadarCard
                overview={overview.data}
                isLoading={overview.isLoading}
                isError={overview.isError}
                error={overview.error}
                onRetry={() => overview.refetch()}
              />

              <Section title="Breakdowns">
                <div className="space-y-5">
                  <div>
                    <div className="mb-2 text-xs font-medium text-muted-foreground">By instrument</div>
                    <QueryBoundary
                      isLoading={byInstrument.isLoading}
                      isError={byInstrument.isError}
                      error={byInstrument.error}
                      onRetry={() => byInstrument.refetch()}
                      isEmpty={(byInstrument.data?.length ?? 0) === 0}
                      emptyFallback={<p className="text-sm text-muted-foreground">No instruments yet.</p>}
                    >
                      {byInstrument.data && <BreakdownTable rows={byInstrument.data} compact />}
                    </QueryBoundary>
                  </div>
                  <div>
                    <div className="mb-2 text-xs font-medium text-muted-foreground">By strategy</div>
                    <QueryBoundary
                      isLoading={byStrategy.isLoading}
                      isError={byStrategy.isError}
                      error={byStrategy.error}
                      onRetry={() => byStrategy.refetch()}
                      isEmpty={(byStrategy.data?.length ?? 0) === 0}
                      emptyFallback={
                        <p className="text-sm text-muted-foreground">
                          Tag trades with strategies to see this breakdown.
                        </p>
                      }
                    >
                      {byStrategy.data && <BreakdownTable rows={byStrategy.data} compact />}
                    </QueryBoundary>
                  </div>
                </div>
              </Section>
            </div>

            {/* Right column */}
            <div className="space-y-5 lg:col-span-7 xl:col-span-8">
              <Section title="Daily P&L">
                <QueryBoundary
                  isLoading={calendar.isLoading}
                  isError={calendar.isError}
                  error={calendar.error}
                  onRetry={() => calendar.refetch()}
                  loadingFallback={<Skeleton className="h-[420px] w-full" />}
                >
                  <PnlCalendar days={calendar.data ?? []} />
                </QueryBoundary>
              </Section>

              <Section title="Day × hour performance">
                <QueryBoundary
                  isLoading={heatmap.isLoading}
                  isError={heatmap.isError}
                  error={heatmap.error}
                  onRetry={() => heatmap.refetch()}
                  loadingFallback={<Skeleton className="h-[220px] w-full" />}
                  isEmpty={(heatmap.data?.length ?? 0) === 0}
                  emptyFallback={<p className="text-sm text-muted-foreground">No session data yet.</p>}
                >
                  {heatmap.data && <PerformanceHeatmap cells={heatmap.data} />}
                </QueryBoundary>
              </Section>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
