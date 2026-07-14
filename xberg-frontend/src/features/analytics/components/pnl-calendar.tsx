"use client";

import { useMemo, useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { formatMoney } from "@/lib/utils/format";
import type { CalendarDay } from "../types";

const DOW = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const MONTHS = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

/** Monday-based weekday index (0=Mon…6=Sun) for a Date. */
function mondayIndex(d: Date): number {
  return (d.getUTCDay() + 6) % 7;
}

interface WeekStat {
  index: number;
  net: number;
  trades: number;
}

export function PnlCalendar({ days }: { days: CalendarDay[] }) {
  const byDate = useMemo(() => {
    const m = new Map<string, CalendarDay>();
    for (const d of days) m.set(d.day.slice(0, 10), d);
    return m;
  }, [days]);

  // Anchor to the most recent month that has data (Date.now unavailable offline).
  const initial = useMemo(() => {
    const last = days.length ? days[days.length - 1]!.day : "2026-07-01";
    const d = new Date(`${last.slice(0, 7)}-01T00:00:00Z`);
    return { year: d.getUTCFullYear(), month: d.getUTCMonth() };
  }, [days]);

  const [{ year, month }, setYm] = useState(initial);

  const { weeks, monthTotal, weekStats } = useMemo(() => {
    const first = new Date(Date.UTC(year, month, 1));
    const daysInMonth = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();
    const lead = mondayIndex(first);

    // Flatten into leading blanks + day cells, then chunk into weeks of 7.
    const flat: (CalendarDay | null)[] = Array.from({ length: lead }, () => null);
    let total = 0;
    for (let day = 1; day <= daysInMonth; day++) {
      const iso = `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
      const rec = byDate.get(iso) ?? null;
      if (rec) total += rec.net_pnl;
      flat.push(rec ?? ({ day: iso, net_pnl: 0, trades: 0, wins: 0, losses: 0 } as CalendarDay));
    }
    while (flat.length % 7 !== 0) flat.push(null);

    const chunked: (CalendarDay | null)[][] = [];
    for (let i = 0; i < flat.length; i += 7) chunked.push(flat.slice(i, i + 7));

    const stats: WeekStat[] = chunked.map((week, i) => {
      let net = 0;
      let trades = 0;
      for (const c of week) {
        if (c && c.trades > 0) {
          net += c.net_pnl;
          trades += c.trades;
        }
      }
      return { index: i + 1, net, trades };
    });

    return { weeks: chunked, monthTotal: total, weekStats: stats };
  }, [year, month, byDate]);

  function shift(delta: number) {
    setYm(({ year: y, month: m }) => {
      const next = new Date(Date.UTC(y, m + delta, 1));
      return { year: next.getUTCFullYear(), month: next.getUTCMonth() };
    });
  }

  return (
    <div className="flex flex-col gap-4 lg:flex-row">
      {/* Calendar grid */}
      <div className="min-w-0 flex-1 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Button variant="outline" size="icon" className="h-8 w-8" onClick={() => shift(-1)}>
              <ChevronLeft className="h-4 w-4" />
            </Button>
            <span className="min-w-[140px] text-center text-sm font-medium">
              {MONTHS[month]} {year}
            </span>
            <Button variant="outline" size="icon" className="h-8 w-8" onClick={() => shift(1)}>
              <ChevronRight className="h-4 w-4" />
            </Button>
          </div>
          <span
            className={cn(
              "text-sm tabular-nums",
              monthTotal > 0 ? "text-profit" : monthTotal < 0 ? "text-loss" : "text-muted-foreground",
            )}
          >
            {formatMoney(monthTotal, "USD", { signed: true })} this month
          </span>
        </div>

        <div className="grid grid-cols-7 gap-1.5">
          {DOW.map((d) => (
            <div key={d} className="pb-1 text-center text-[11px] font-medium text-muted-foreground">
              {d}
            </div>
          ))}
          {weeks.flat().map((cell, i) =>
            cell === null ? (
              <div key={`blank-${i}`} />
            ) : (
              <div
                key={cell.day}
                className={cn(
                  "flex min-h-[72px] flex-col justify-between rounded-md border border-border/60 p-1.5",
                  cell.trades > 0 && cell.net_pnl > 0 && "border-profit/30 bg-profit/10",
                  cell.trades > 0 && cell.net_pnl < 0 && "border-loss/30 bg-loss/10",
                )}
              >
                <span className="text-[11px] text-muted-foreground">
                  {Number(cell.day.slice(8, 10))}
                </span>
                {cell.trades > 0 && (
                  <div>
                    <div
                      className={cn(
                        "text-xs font-medium tabular-nums",
                        cell.net_pnl > 0 ? "text-profit" : cell.net_pnl < 0 ? "text-loss" : "",
                      )}
                    >
                      {formatMoney(cell.net_pnl, "USD", { compact: true, signed: true })}
                    </div>
                    <div className="text-[10px] text-muted-foreground">
                      {cell.trades} {cell.trades === 1 ? "trade" : "trades"}
                    </div>
                  </div>
                )}
              </div>
            ),
          )}
        </div>
      </div>

      {/* Weekly stats sidebar */}
      <div className="shrink-0 lg:w-44">
        <div className="mb-2 text-[11px] font-medium uppercase tracking-wide text-muted-foreground">
          Weekly stats
        </div>
        <div className="space-y-1.5">
          {weekStats.map((w) => (
            <div
              key={w.index}
              className="flex items-center justify-between rounded-md border border-border/60 bg-card/40 px-3 py-2"
            >
              <div className="text-xs text-muted-foreground">Week {w.index}</div>
              <div className="text-right">
                <div
                  className={cn(
                    "text-sm font-medium tabular-nums",
                    w.net > 0 ? "text-profit" : w.net < 0 ? "text-loss" : "text-muted-foreground",
                  )}
                >
                  {w.trades > 0 ? formatMoney(w.net, "USD", { compact: true, signed: true }) : "—"}
                </div>
                <div className="text-[10px] text-muted-foreground tabular-nums">
                  {w.trades} {w.trades === 1 ? "trade" : "trades"}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
