/**
 * Trades DTOs + Zod schemas — mirror the backend contract
 * (`modules/trades/presentation/v1/schemas.py`, `core/pagination`, and
 * `shared/domain/enums.py`). Money comes back as Decimal → JSON string|number,
 * so all monetary fields use `z.coerce.number()`.
 */
import { z } from "zod";

// --- Enums (mirror shared/domain/enums.py) ---------------------------------

export const TRADE_DIRECTIONS = ["long", "short"] as const;
export type TradeDirection = (typeof TRADE_DIRECTIONS)[number];

export const TRADE_STATUSES = ["open", "closed", "cancelled"] as const;
export type TradeStatus = (typeof TRADE_STATUSES)[number];

export const TRADE_SOURCES = ["manual", "csv_import", "auto_sync", "backtest"] as const;
export type TradeSource = (typeof TRADE_SOURCES)[number];

export const TRADE_OUTCOMES = ["win", "loss", "breakeven"] as const;
export type TradeOutcome = (typeof TRADE_OUTCOMES)[number];

/** Sort fields the backend allows (mirrors `_SORTABLE`). */
export const SORTABLE_FIELDS = [
  "entry_time",
  "exit_time",
  "created_at",
  "pnl",
  "symbol",
  "position_size",
  "r_multiple",
] as const;
export type SortableField = (typeof SORTABLE_FIELDS)[number];

export const SOURCE_LABELS: Record<TradeSource, string> = {
  manual: "Manual",
  csv_import: "CSV import",
  auto_sync: "Auto sync",
  backtest: "Backtest",
};

// --- Response shapes --------------------------------------------------------

const decimal = z.coerce.number();

export const tradeSchema = z.object({
  id: z.string().uuid(),
  account_id: z.string().uuid(),
  strategy_id: z.string().uuid().nullable(),
  symbol: z.string(),
  direction: z.enum(TRADE_DIRECTIONS),
  status: z.enum(TRADE_STATUSES),
  source: z.enum(TRADE_SOURCES),
  entry_price: decimal.nullable(),
  exit_price: decimal.nullable(),
  entry_time: z.string().nullable(),
  exit_time: z.string().nullable(),
  position_size: decimal,
  stop_loss: decimal.nullable(),
  take_profit: decimal.nullable(),
  pnl: decimal,
  commission: decimal,
  swap: decimal,
  r_multiple: decimal.nullable(),
  external_trade_id: z.string().nullable(),
  hold_duration_seconds: z.number().nullable(),
  created_at: z.string(),
});
export type Trade = z.infer<typeof tradeSchema>;

export const pageMetaSchema = z.object({
  page: z.number(),
  size: z.number(),
  total: z.number(),
  pages: z.number(),
});
export type PageMeta = z.infer<typeof pageMetaSchema>;

export const tradePageSchema = z.object({
  items: z.array(tradeSchema),
  meta: pageMetaSchema,
});
export type TradePage = z.infer<typeof tradePageSchema>;

export const tradeStatsSchema = z.object({
  total: z.number(),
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
  total_commission: z.number(),
});
export type TradeStats = z.infer<typeof tradeStatsSchema>;

// --- Filter / query params --------------------------------------------------

/** List query params mirroring the backend `list_trades` signature. */
export interface TradeFilter {
  account_id?: string;
  strategy_id?: string;
  symbol?: string;
  direction?: TradeDirection;
  status?: TradeStatus;
  source?: TradeSource;
  date_from?: string;
  date_to?: string;
  outcome?: TradeOutcome;
  search?: string;
  sort?: string;
  page?: number;
  size?: number;
}

// --- Create / update inputs -------------------------------------------------

/** Optional numeric field from a text/number input: "" → undefined, else Number. */
const optionalNumber = z.preprocess(
  (v) => (v === "" || v == null ? undefined : Number(v)),
  z.number().optional(),
);

export const createTradeSchema = z.object({
  account_id: z.string().uuid("Select an account"),
  symbol: z.string().min(1, "Required").max(64),
  direction: z.enum(TRADE_DIRECTIONS),
  position_size: z.coerce.number().gt(0, "Must be greater than 0"),
  status: z.enum(TRADE_STATUSES).default("closed"),
  entry_price: optionalNumber,
  exit_price: optionalNumber,
  entry_time: z.string().optional(),
  exit_time: z.string().optional(),
  stop_loss: optionalNumber,
  take_profit: optionalNumber,
  commission: z.coerce.number().min(0).default(0),
  swap: z.coerce.number().default(0),
});
export type CreateTradeInput = z.input<typeof createTradeSchema>;
export type CreateTradePayload = z.output<typeof createTradeSchema>;

export const updateTradeSchema = createTradeSchema.partial().omit({ account_id: true });
export type UpdateTradeInput = z.input<typeof updateTradeSchema>;
