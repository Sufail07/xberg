"use client";

import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  type TooltipProps,
} from "recharts";
import type { Overview } from "../types";

export interface RadarAxis {
  metric: string;
  /** Normalised 0–100 score used to draw the hexagon. */
  score: number;
  /** Human-readable raw value for the tooltip. */
  raw: string;
}

const clamp = (v: number, lo = 0, hi = 100) => Math.max(lo, Math.min(hi, v));

/**
 * Derive the six radar axes from the analytics overview. Win %, Profit factor,
 * Avg win/loss and Max drawdown come straight from the endpoint; Recovery
 * factor (net P&L ÷ max drawdown) and Consistency (inverse of how much a single
 * outlier trade dominates gross P&L) are derived from the same fields — no new
 * backend contract. Every axis is normalised to 0–100 so the hexagon is
 * comparable across very different metric ranges.
 *
 * Full-score (100) calibration, tuned to the user's standards:
 *   Win %          60%   → 100
 *   Profit factor  2.0   → 100
 *   Avg W/L        1.5×  → 100
 *   Recovery       5.0×  → 100
 *   Max DD         0 at 30% drawdown (inverted; smaller DD scores higher)
 *   Consistency    outlier-concentration inverse (already 0–100)
 */
export function buildRadarData(o: Overview): RadarAxis[] {
  const winLossRatio = o.avg_loss !== 0 ? o.avg_win / Math.abs(o.avg_loss) : o.avg_win > 0 ? 3 : 0;
  const recovery =
    o.max_drawdown > 0 ? o.net_pnl / o.max_drawdown : o.net_pnl > 0 ? 5 : 0;

  // Consistency: 1 − average outlier concentration (largest trade ÷ gross side).
  const winConc = o.gross_profit > 0 ? o.largest_win / o.gross_profit : 1;
  const lossConc = o.gross_loss > 0 ? Math.abs(o.largest_loss) / o.gross_loss : 0;
  const consistency = clamp((1 - (winConc + lossConc) / 2) * 100);

  return [
    { metric: "Win %", score: clamp((o.win_rate / 60) * 100), raw: `${o.win_rate.toFixed(1)}%` },
    {
      metric: "Profit Factor",
      score: o.profit_factor != null ? clamp((o.profit_factor / 2) * 100) : 0,
      raw: o.profit_factor != null ? o.profit_factor.toFixed(2) : "—",
    },
    {
      metric: "Avg W/L",
      score: clamp((winLossRatio / 1.5) * 100),
      raw: winLossRatio > 0 ? `${winLossRatio.toFixed(2)}×` : "—",
    },
    {
      metric: "Recovery",
      score: clamp((recovery / 5) * 100),
      raw: recovery > 0 ? `${recovery.toFixed(2)}×` : "—",
    },
    {
      metric: "Max DD",
      // Inverted — a smaller drawdown scores higher; hits 0 at 30% drawdown.
      score: clamp(100 - o.max_drawdown_pct * (100 / 30)),
      raw: `${o.max_drawdown_pct.toFixed(1)}%`,
    },
    { metric: "Consistency", score: consistency, raw: `${consistency.toFixed(0)}/100` },
  ];
}

/** Average of the six axis scores — a single "trade quality" headline number. */
export function radarOverall(axes: RadarAxis[]): number {
  if (!axes.length) return 0;
  return Math.round(axes.reduce((s, a) => s + a.score, 0) / axes.length);
}

function RadarTooltip({ active, payload }: TooltipProps<number, string>) {
  if (!active || !payload?.length) return null;
  const p = payload[0]!.payload as RadarAxis;
  return (
    <div className="rounded-md border border-border bg-popover px-3 py-2 text-xs shadow-md">
      <div className="font-medium">{p.metric}</div>
      <div className="tabular-nums text-muted-foreground">
        {p.raw} · score {Math.round(p.score)}
      </div>
    </div>
  );
}

/** Grayscale 6-axis performance radar (hexagon), matching the dark stat-card look. */
export function PerformanceRadar({ data }: { data: RadarAxis[] }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <RadarChart data={data} outerRadius="72%">
        <PolarGrid stroke="hsl(var(--border))" />
        <PolarAngleAxis
          dataKey="metric"
          tick={{ fill: "hsl(var(--muted-foreground))", fontSize: 11 }}
        />
        <Radar
          dataKey="score"
          stroke="hsl(var(--chart-1))"
          strokeWidth={2}
          fill="hsl(var(--chart-2))"
          fillOpacity={0.3}
          isAnimationActive={false}
        />
        <Tooltip content={<RadarTooltip />} />
      </RadarChart>
    </ResponsiveContainer>
  );
}
