/**
 * Analytics DTOs — Zod mirrors of the backend analytics schemas
 * (`modules/analytics/presentation/v1/schemas.py`). Overview drives dashboard
 * KPIs; equity-curve drives the dashboard chart. Calendar/heatmap/breakdowns
 * land with the full analytics slice.
 */
import { z } from "zod";

export const overviewSchema = z.object({
  total_trades: z.number(),
  wins: z.number(),
  losses: z.number(),
  breakeven: z.number(),
  win_rate: z.number(),
  net_pnl: z.number(),
  gross_profit: z.number(),
  gross_loss: z.number(),
  profit_factor: z.number().nullable(),
  expectancy: z.number(),
  avg_win: z.number(),
  avg_loss: z.number(),
  largest_win: z.number(),
  largest_loss: z.number(),
  avg_hold_seconds: z.number(),
  current_streak: z.number(),
  longest_win_streak: z.number(),
  longest_loss_streak: z.number(),
  max_drawdown: z.number(),
  max_drawdown_pct: z.number(),
});
export type Overview = z.infer<typeof overviewSchema>;

export const equityCurvePointSchema = z.object({
  timestamp: z.string(),
  equity: z.number(),
  drawdown: z.number(),
  drawdown_pct: z.number(),
});
export type EquityCurvePoint = z.infer<typeof equityCurvePointSchema>;

export const equityCurveSchema = z.object({
  starting_balance: z.number(),
  ending_balance: z.number(),
  max_drawdown: z.number(),
  max_drawdown_pct: z.number(),
  longest_drawdown_seconds: z.number(),
  points: z.array(equityCurvePointSchema),
});
export type EquityCurve = z.infer<typeof equityCurveSchema>;

export const calendarDaySchema = z.object({
  day: z.string(), // ISO date (YYYY-MM-DD)
  net_pnl: z.coerce.number(),
  trades: z.number(),
  wins: z.number(),
  losses: z.number(),
});
export type CalendarDay = z.infer<typeof calendarDaySchema>;

export const heatCellSchema = z.object({
  weekday: z.number(), // 0 = Monday … 6 = Sunday
  hour: z.number(), // 0–23
  net_pnl: z.coerce.number(),
  trades: z.number(),
  win_rate: z.number(),
});
export type HeatCell = z.infer<typeof heatCellSchema>;

export const breakdownRowSchema = z.object({
  key: z.string(),
  label: z.string(),
  trades: z.number(),
  wins: z.number(),
  win_rate: z.number(),
  net_pnl: z.coerce.number(),
  profit_factor: z.number().nullable(),
});
export type BreakdownRow = z.infer<typeof breakdownRowSchema>;

/** Scope filter shared by every analytics endpoint (account/strategy/date). */
export interface AnalyticsFilter {
  account_id?: string;
  strategy_id?: string;
  date_from?: string;
  date_to?: string;
}
