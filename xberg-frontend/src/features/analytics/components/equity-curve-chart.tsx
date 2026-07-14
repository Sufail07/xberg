"use client";

import { useMemo } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  type TooltipProps,
} from "recharts";
import { formatMoney } from "@/lib/utils/format";
import type { EquityCurve } from "../types";

const dateFmt = new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric" });

function CurveTooltip({ active, payload }: TooltipProps<number, string>) {
  if (!active || !payload?.length) return null;
  const p = payload[0]!.payload as {
    timestamp: string;
    equity: number;
    drawdown_pct: number;
  };
  return (
    <div className="rounded-md border border-border bg-popover px-3 py-2 text-xs shadow-md">
      <div className="mb-1 text-muted-foreground">
        {new Date(p.timestamp).toLocaleString("en-US", {
          month: "short",
          day: "numeric",
          hour: "numeric",
          minute: "2-digit",
        })}
      </div>
      <div className="font-medium tabular-nums">{formatMoney(p.equity)}</div>
      {p.drawdown_pct > 0 && (
        <div className="tabular-nums text-loss">
          −{p.drawdown_pct.toFixed(2)}% drawdown
        </div>
      )}
    </div>
  );
}

/**
 * Equity curve as a soft-black area chart. Grayscale by design — a single light
 * stroke over a fading fill, hairline grid, tabular tooltip. No colour except a
 * red drawdown note in the tooltip.
 */
export function EquityCurveChart({ data }: { data: EquityCurve }) {
  const points = useMemo(
    () => data.points.map((p) => ({ ...p, t: new Date(p.timestamp).getTime() })),
    [data.points],
  );

  return (
    <ResponsiveContainer width="100%" height={260}>
      <AreaChart data={points} margin={{ top: 8, right: 8, bottom: 0, left: 8 }}>
        <defs>
          <linearGradient id="equityFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="hsl(var(--chart-2))" stopOpacity={0.35} />
            <stop offset="100%" stopColor="hsl(var(--chart-2))" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid
          stroke="hsl(var(--border))"
          strokeDasharray="3 3"
          vertical={false}
        />
        <XAxis
          dataKey="timestamp"
          tickFormatter={(v: string) => dateFmt.format(new Date(v))}
          tick={{ fill: "hsl(var(--muted-foreground))", fontSize: 11 }}
          axisLine={false}
          tickLine={false}
          minTickGap={40}
        />
        <YAxis
          dataKey="equity"
          tickFormatter={(v: number) => formatMoney(v, "USD", { compact: true })}
          tick={{ fill: "hsl(var(--muted-foreground))", fontSize: 11 }}
          axisLine={false}
          tickLine={false}
          width={56}
          domain={["auto", "auto"]}
        />
        <Tooltip
          content={<CurveTooltip />}
          cursor={{ stroke: "hsl(var(--border))", strokeWidth: 1 }}
        />
        <Area
          type="monotone"
          dataKey="equity"
          stroke="hsl(var(--chart-1))"
          strokeWidth={2}
          fill="url(#equityFill)"
          dot={false}
          activeDot={{ r: 3, fill: "hsl(var(--foreground))" }}
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}
