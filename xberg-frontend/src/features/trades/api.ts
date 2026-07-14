/**
 * Trades API — same-origin BFF calls to `/api/trades`. Responses are validated
 * against the mirror schemas so contract drift surfaces immediately.
 */
"use client";

import { http } from "@/lib/api/client";
import {
  tradePageSchema,
  tradeSchema,
  tradeStatsSchema,
  type CreateTradePayload,
  type Trade,
  type TradeFilter,
  type TradePage,
  type TradeStats,
  type UpdateTradeInput,
} from "./types";

const BASE = "/trades";

/** Serialise a filter into a query string, dropping empty values. */
export function tradeQuery(filter?: TradeFilter): string {
  if (!filter) return "";
  const params = new URLSearchParams();
  for (const [k, v] of Object.entries(filter)) {
    if (v !== undefined && v !== "" && v !== null) params.set(k, String(v));
  }
  const s = params.toString();
  return s ? `?${s}` : "";
}

/** Strip undefined so PATCH/POST only send provided fields. */
function compact<T extends Record<string, unknown>>(obj: T): Partial<T> {
  const out: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(obj)) {
    if (v !== undefined) out[k] = v;
  }
  return out as Partial<T>;
}

export const tradesApi = {
  async list(filter?: TradeFilter): Promise<TradePage> {
    return tradePageSchema.parse(await http.get<unknown>(`${BASE}${tradeQuery(filter)}`));
  },

  async stats(filter?: TradeFilter): Promise<TradeStats> {
    // /stats accepts the same filter minus pagination/sort.
    const rest: TradeFilter = { ...filter };
    delete rest.page;
    delete rest.size;
    delete rest.sort;
    return tradeStatsSchema.parse(await http.get<unknown>(`${BASE}/stats${tradeQuery(rest)}`));
  },

  async get(id: string): Promise<Trade> {
    return tradeSchema.parse(await http.get<unknown>(`${BASE}/${id}`));
  },

  async create(input: CreateTradePayload): Promise<Trade> {
    return tradeSchema.parse(await http.post<unknown>(BASE, compact({ ...input })));
  },

  async update(id: string, input: UpdateTradeInput): Promise<Trade> {
    return tradeSchema.parse(
      await http.patch<unknown>(`${BASE}/${id}`, compact({ ...input })),
    );
  },

  async remove(id: string): Promise<{ message: string }> {
    return http.delete<{ message: string }>(`${BASE}/${id}`);
  },
};
