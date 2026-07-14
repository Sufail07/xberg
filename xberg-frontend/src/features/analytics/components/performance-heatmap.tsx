"use client";

import { useMemo } from "react";
import { formatMoney } from "@/lib/utils/format";
import { cn } from "@/lib/utils";
import type { HeatCell } from "../types";

const WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

/**
 * Day-of-week × hour heatmap. weekday 0=Mon…6=Sun, hour 0–23 (backend already
 * remaps). Cell tint: green scaled by profit, red by loss, neutral when flat —
 * intensity relative to the largest |net_pnl| in the set.
 */
export function PerformanceHeatmap({ cells }: { cells: HeatCell[] }) {
  const { grid, maxAbs, hours } = useMemo(() => {
    const map = new Map<string, HeatCell>();
    let max = 0;
    const hourSet = new Set<number>();
    for (const c of cells) {
      map.set(`${c.weekday}-${c.hour}`, c);
      max = Math.max(max, Math.abs(c.net_pnl));
      hourSet.add(c.hour);
    }
    // Show the active hour range (fallback to a sensible session window).
    const hs = [...hourSet].sort((a, b) => a - b);
    const lo = hs.length ? hs[0]! : 0;
    const hi = hs.length ? hs[hs.length - 1]! : 23;
    const range: number[] = [];
    for (let h = lo; h <= hi; h++) range.push(h);
    return { grid: map, maxAbs: max || 1, hours: range };
  }, [cells]);

  function cellStyle(cell?: HeatCell): React.CSSProperties {
    if (!cell || cell.trades === 0) return { backgroundColor: "hsl(var(--muted))" };
    const intensity = Math.min(1, Math.abs(cell.net_pnl) / maxAbs);
    const alpha = 0.15 + intensity * 0.75;
    const color = cell.net_pnl >= 0 ? "var(--profit)" : "var(--loss)";
    return { backgroundColor: `hsl(${color} / ${alpha})` };
  }

  return (
    <div className="overflow-x-auto">
      <div className="inline-block min-w-full">
        <div className="flex">
          <div className="w-10 shrink-0" />
          {hours.map((h) => (
            <div
              key={h}
              className="w-8 shrink-0 text-center text-[10px] tabular-nums text-muted-foreground"
            >
              {h}
            </div>
          ))}
        </div>
        {WEEKDAYS.map((label, wd) => (
          <div key={wd} className="flex items-center">
            <div className="w-10 shrink-0 pr-2 text-right text-[11px] text-muted-foreground">
              {label}
            </div>
            {hours.map((h) => {
              const cell = grid.get(`${wd}-${h}`);
              return (
                <div key={h} className="p-0.5">
                  <div
                    className={cn(
                      "group relative h-8 w-7 rounded-sm",
                      cell && cell.trades > 0 && "cursor-default",
                    )}
                    style={cellStyle(cell)}
                    title={
                      cell && cell.trades > 0
                        ? `${label} ${h}:00 — ${formatMoney(cell.net_pnl, "USD", {
                            signed: true,
                          })} · ${cell.trades} trades · ${cell.win_rate.toFixed(0)}% win`
                        : `${label} ${h}:00 — no trades`
                    }
                  />
                </div>
              );
            })}
          </div>
        ))}
        <div className="mt-3 flex items-center gap-2 text-[11px] text-muted-foreground">
          <span>Loss</span>
          <span className="h-3 w-6 rounded-sm" style={{ backgroundColor: "hsl(var(--loss) / 0.8)" }} />
          <span className="h-3 w-6 rounded-sm" style={{ backgroundColor: "hsl(var(--muted))" }} />
          <span className="h-3 w-6 rounded-sm" style={{ backgroundColor: "hsl(var(--profit) / 0.8)" }} />
          <span>Profit</span>
        </div>
      </div>
    </div>
  );
}
