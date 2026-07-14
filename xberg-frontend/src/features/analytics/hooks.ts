"use client";

import { useQuery } from "@tanstack/react-query";
import { queryKeys } from "@/lib/query/keys";
import { analyticsApi } from "./api";
import type {
  AnalyticsFilter,
  BreakdownRow,
  CalendarDay,
  EquityCurve,
  HeatCell,
  Overview,
} from "./types";

export function useOverview(filter?: AnalyticsFilter) {
  return useQuery<Overview>({
    queryKey: queryKeys.analytics.overview(filter),
    queryFn: () => analyticsApi.overview(filter),
  });
}

export function useEquityCurve(filter?: AnalyticsFilter) {
  return useQuery<EquityCurve>({
    queryKey: queryKeys.analytics.equityCurve(filter),
    queryFn: () => analyticsApi.equityCurve(filter),
  });
}

export function useCalendar(filter?: AnalyticsFilter) {
  return useQuery<CalendarDay[]>({
    queryKey: queryKeys.analytics.calendar(filter),
    queryFn: () => analyticsApi.calendar(filter),
  });
}

export function useHeatmap(filter?: AnalyticsFilter) {
  return useQuery<HeatCell[]>({
    queryKey: queryKeys.analytics.heatmap(filter),
    queryFn: () => analyticsApi.heatmap(filter),
  });
}

export function useByStrategy(filter?: AnalyticsFilter) {
  return useQuery<BreakdownRow[]>({
    queryKey: queryKeys.analytics.byStrategy(filter),
    queryFn: () => analyticsApi.byStrategy(filter),
  });
}

export function useByInstrument(filter?: AnalyticsFilter) {
  return useQuery<BreakdownRow[]>({
    queryKey: queryKeys.analytics.byInstrument(filter),
    queryFn: () => analyticsApi.byInstrument(filter),
  });
}
