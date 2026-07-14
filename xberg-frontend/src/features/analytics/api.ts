"use client";

import { http } from "@/lib/api/client";
import {
  breakdownRowSchema,
  calendarDaySchema,
  equityCurveSchema,
  heatCellSchema,
  overviewSchema,
  type AnalyticsFilter,
  type BreakdownRow,
  type CalendarDay,
  type EquityCurve,
  type HeatCell,
  type Overview,
} from "./types";

function queryString(filter?: AnalyticsFilter): string {
  if (!filter) return "";
  const params = new URLSearchParams();
  for (const [k, v] of Object.entries(filter)) {
    if (v) params.set(k, v);
  }
  const s = params.toString();
  return s ? `?${s}` : "";
}

export const analyticsApi = {
  async overview(filter?: AnalyticsFilter): Promise<Overview> {
    const data = await http.get<unknown>(`/analytics/overview${queryString(filter)}`);
    return overviewSchema.parse(data);
  },

  async equityCurve(filter?: AnalyticsFilter): Promise<EquityCurve> {
    const data = await http.get<unknown>(`/analytics/equity-curve${queryString(filter)}`);
    return equityCurveSchema.parse(data);
  },

  async calendar(filter?: AnalyticsFilter): Promise<CalendarDay[]> {
    const data = await http.get<unknown[]>(`/analytics/calendar${queryString(filter)}`);
    return data.map((d) => calendarDaySchema.parse(d));
  },

  async heatmap(filter?: AnalyticsFilter): Promise<HeatCell[]> {
    const data = await http.get<unknown[]>(`/analytics/heatmap${queryString(filter)}`);
    return data.map((c) => heatCellSchema.parse(c));
  },

  async byStrategy(filter?: AnalyticsFilter): Promise<BreakdownRow[]> {
    const data = await http.get<unknown[]>(`/analytics/by-strategy${queryString(filter)}`);
    return data.map((r) => breakdownRowSchema.parse(r));
  },

  async byInstrument(filter?: AnalyticsFilter): Promise<BreakdownRow[]> {
    const data = await http.get<unknown[]>(`/analytics/by-instrument${queryString(filter)}`);
    return data.map((r) => breakdownRowSchema.parse(r));
  },
};
