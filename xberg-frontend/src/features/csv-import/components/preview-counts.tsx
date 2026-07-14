"use client";

import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import { formatNumber } from "@/lib/utils/format";
import type { BatchPreview } from "../types";

/**
 * Row-count summary for a staged batch: total / valid / duplicate / invalid.
 * Valid trends profit-green, invalid trends loss-red, duplicates stay neutral —
 * matching the sample-table status colours in the import view.
 */
export function PreviewCounts({ batch }: { batch: BatchPreview }) {
  const tiles: { label: string; value: number; tone: "flat" | "profit" | "loss" }[] = [
    { label: "Total rows", value: batch.total_rows, tone: "flat" },
    { label: "Valid", value: batch.valid_rows, tone: "profit" },
    { label: "Duplicates", value: batch.duplicate_rows, tone: "flat" },
    { label: "Invalid", value: batch.invalid_rows, tone: "loss" },
  ];

  return (
    <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
      {tiles.map((t) => (
        <Card key={t.label} className="p-4">
          <span className="text-[11px] font-medium uppercase tracking-wide text-muted-foreground">
            {t.label}
          </span>
          <div
            className={cn(
              "mt-2 text-2xl font-semibold tabular-nums",
              t.tone === "profit" && t.value > 0 && "text-profit",
              t.tone === "loss" && t.value > 0 && "text-loss",
            )}
          >
            {formatNumber(t.value)}
          </div>
        </Card>
      ))}
    </div>
  );
}
