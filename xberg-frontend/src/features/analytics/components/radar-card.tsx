"use client";

import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { QueryBoundary } from "@/components/shared/query-boundary";
import type { Overview } from "../types";
import { PerformanceRadar, buildRadarData, radarOverall } from "./radar-chart";

interface RadarCardProps {
  overview?: Overview;
  isLoading: boolean;
  isError: boolean;
  error?: unknown;
  onRetry?: () => void;
}

/** Standalone 6-axis performance radar card with an overall score. */
export function RadarCard({ overview, isLoading, isError, error, onRetry }: RadarCardProps) {
  const radar = overview ? buildRadarData(overview) : [];

  return (
    <Card className="p-5">
      <div className="mb-4 flex items-start justify-between gap-3">
        <h2 className="text-sm font-medium text-muted-foreground">Trade quality</h2>
        {overview && radar.length > 0 && (
          <p className="text-xl font-semibold tabular-nums">
            {radarOverall(radar)}
            <span className="ml-1 text-xs font-normal text-muted-foreground">/ 100</span>
          </p>
        )}
      </div>

      <QueryBoundary
        isLoading={isLoading}
        isError={isError}
        error={error}
        onRetry={onRetry}
        loadingFallback={<Skeleton className="h-[260px] w-full" />}
        isEmpty={radar.length === 0}
        emptyFallback={
          <p className="py-16 text-center text-sm text-muted-foreground">
            Not enough data yet.
          </p>
        }
      >
        {radar.length > 0 && <PerformanceRadar data={radar} />}
      </QueryBoundary>
    </Card>
  );
}
