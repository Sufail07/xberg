import * as React from "react";
import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";

interface KpiCardProps {
  /** Uppercase micro-label, e.g. "WIN RATE". */
  label: string;
  /** Pre-formatted big value, e.g. "68.75". */
  value: React.ReactNode;
  /** Optional unit rendered small next to the value, e.g. "%". */
  unit?: string;
  /** Signed delta in percent; colours + arrow derived from sign. */
  delta?: number | null;
  /** Small print under the value (e.g. comparison label). */
  hint?: string;
  /** Sparkline / mini progress slot, rendered under the value. */
  chart?: React.ReactNode;
  /** Right-aligned marker (e.g. a tier badge). */
  badge?: React.ReactNode;
  loading?: boolean;
  className?: string;
}

/**
 * KPI tile: strong number hierarchy on a soft-black surface. Matches the stat
 * cards in the reference (AVG WIN / WIN RATE / SUM GAIN). Money/stat values use
 * tabular figures so columns of tiles align.
 */
export function KpiCard({
  label,
  value,
  unit,
  delta,
  hint,
  chart,
  badge,
  loading,
  className,
}: KpiCardProps) {
  const tone =
    delta == null || delta === 0 ? "flat" : delta > 0 ? "up" : "down";

  return (
    <Card className={cn("p-4", className)}>
      <div className="flex items-start justify-between gap-2">
        <span className="text-[11px] font-medium uppercase tracking-wide text-muted-foreground">
          {label}
        </span>
        {badge}
      </div>

      {loading ? (
        <Skeleton className="mt-3 h-8 w-24" />
      ) : (
        <div className="mt-2 flex items-baseline gap-1">
          <span className="text-2xl font-semibold tabular-nums">{value}</span>
          {unit && (
            <span className="text-sm font-medium text-muted-foreground">
              {unit}
            </span>
          )}
        </div>
      )}

      {(delta != null || hint) && !loading && (
        <div className="mt-1 flex items-center gap-1.5 text-xs">
          {delta != null && (
            <span
              className={cn(
                "inline-flex items-center gap-0.5 font-medium tabular-nums",
                tone === "up" && "text-profit",
                tone === "down" && "text-loss",
                tone === "flat" && "text-muted-foreground",
              )}
            >
              {tone === "up" && <ArrowUpRight className="h-3 w-3" />}
              {tone === "down" && <ArrowDownRight className="h-3 w-3" />}
              {Math.abs(delta).toFixed(2)}%
            </span>
          )}
          {hint && <span className="text-muted-foreground">{hint}</span>}
        </div>
      )}

      {chart && <div className="mt-3">{chart}</div>}
    </Card>
  );
}
