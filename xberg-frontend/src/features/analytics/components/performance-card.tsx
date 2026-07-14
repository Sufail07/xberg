"use client";

import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { QueryBoundary } from "@/components/shared/query-boundary";
import { formatMoney } from "@/lib/utils/format";
import type { EquityCurve } from "../types";
import { EquityCurveChart } from "./equity-curve-chart";

interface PerformanceCardProps {
  curve?: EquityCurve;
  isLoading: boolean;
  isError: boolean;
  error?: unknown;
  onRetry?: () => void;
}

/** Equity curve card. */
export function PerformanceCard({
  curve,
  isLoading,
  isError,
  error,
  onRetry,
}: PerformanceCardProps) {
  const enoughCurve = (curve?.points.length ?? 0) >= 2;

  return (
    <Card className="p-5">
      <div className="mb-4 flex items-start justify-between gap-3">
        <div>
          <h2 className="text-sm font-medium text-muted-foreground">Equity curve</h2>
          {curve && (
            <p className="mt-1 text-xl font-semibold tabular-nums">
              {formatMoney(curve.ending_balance)}
              <span className="ml-2 text-xs font-normal text-muted-foreground">
                from {formatMoney(curve.starting_balance)}
              </span>
            </p>
          )}
        </div>
      </div>

      <QueryBoundary
        isLoading={isLoading}
        isError={isError}
        error={error}
        onRetry={onRetry}
        loadingFallback={<Skeleton className="h-[260px] w-full" />}
        isEmpty={!enoughCurve}
        emptyFallback={
          <p className="py-16 text-center text-sm text-muted-foreground">
            Not enough data yet.
          </p>
        }
      >
        {curve && <EquityCurveChart data={curve} />}
      </QueryBoundary>
    </Card>
  );
}
