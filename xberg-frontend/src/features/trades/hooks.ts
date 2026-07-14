/**
 * Trades hooks (TanStack Query). List + stats share the same filter object so
 * they stay in sync. Mutations invalidate trades, stats, analytics overview and
 * portfolio (a new/edited trade shifts headline numbers and balances).
 */
"use client";

import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { queryKeys } from "@/lib/query/keys";
import { tradesApi } from "./api";
import type {
  CreateTradePayload,
  Trade,
  TradeFilter,
  TradePage,
  TradeStats,
  UpdateTradeInput,
} from "./types";

export function useTrades(filter?: TradeFilter) {
  return useQuery<TradePage>({
    queryKey: queryKeys.trades.list(filter),
    queryFn: () => tradesApi.list(filter),
    placeholderData: keepPreviousData, // smooth pagination/filtering
  });
}

export function useTradeStats(filter?: TradeFilter) {
  return useQuery<TradeStats>({
    queryKey: queryKeys.trades.stats(filter),
    queryFn: () => tradesApi.stats(filter),
  });
}

export function useTrade(id: string | null) {
  return useQuery<Trade>({
    queryKey: queryKeys.trades.detail(id ?? ""),
    queryFn: () => tradesApi.get(id!),
    enabled: !!id,
  });
}

function useInvalidateTrades() {
  const qc = useQueryClient();
  return () => {
    qc.invalidateQueries({ queryKey: queryKeys.trades.all() });
    qc.invalidateQueries({ queryKey: queryKeys.analytics.overview() });
    qc.invalidateQueries({ queryKey: queryKeys.tradingAccounts.portfolio() });
  };
}

export function useCreateTrade() {
  const invalidate = useInvalidateTrades();
  return useMutation({
    mutationFn: (input: CreateTradePayload) => tradesApi.create(input),
    onSuccess: invalidate,
  });
}

export function useUpdateTrade() {
  const invalidate = useInvalidateTrades();
  return useMutation({
    mutationFn: (vars: { id: string; input: UpdateTradeInput }) =>
      tradesApi.update(vars.id, vars.input),
    onSuccess: invalidate,
  });
}

export function useDeleteTrade() {
  const invalidate = useInvalidateTrades();
  return useMutation({
    mutationFn: (id: string) => tradesApi.remove(id),
    onSuccess: invalidate,
  });
}
