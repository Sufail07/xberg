/**
 * Trading-accounts DTOs + Zod schemas — mirror the backend contract
 * (backend `modules/trading_accounts/presentation/v1/schemas.py` and
 * `shared/domain/enums.py`). Credentials are WRITE-ONLY: never present on any
 * response, which only exposes `has_credentials`.
 */
import { z } from "zod";

// --- Enums (mirror shared/domain/enums.py) ---------------------------------

export const BROKER_PLATFORMS = [
  "manual",
  "mt5",
  "ctrader",
  "tradelocker",
  "tradovate",
  "ninjatrader",
  "ibkr",
  "binance",
  "bybit",
] as const;
export type BrokerPlatform = (typeof BROKER_PLATFORMS)[number];

/** Platforms that actually sync (and thus accept credentials) today. The rest
 *  are manual or roadmap-reserved. Drives the credentials UI. */
export const SYNCABLE_PLATFORMS: BrokerPlatform[] = [
  "mt5",
  "ctrader",
  "tradelocker",
];

export const ACCOUNT_TYPES = ["demo", "live"] as const;
export type AccountType = (typeof ACCOUNT_TYPES)[number];

export const CURRENCIES = ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF"] as const;
export type Currency = (typeof CURRENCIES)[number];

export const SYNC_STATUSES = [
  "pending",
  "syncing",
  "active",
  "error",
  "disabled",
] as const;
export type SyncStatus = (typeof SYNC_STATUSES)[number];

export const PLATFORM_LABELS: Record<BrokerPlatform, string> = {
  manual: "Manual",
  mt5: "MetaTrader 5",
  ctrader: "cTrader",
  tradelocker: "TradeLocker",
  tradovate: "Tradovate",
  ninjatrader: "NinjaTrader",
  ibkr: "Interactive Brokers",
  binance: "Binance",
  bybit: "Bybit",
};

// --- Response shapes --------------------------------------------------------

/** Monetary strings come back as Decimal → JSON string or number; coerce. */
const decimal = z.coerce.number();

export const accountSchema = z.object({
  id: z.string().uuid(),
  name: z.string(),
  platform: z.enum(BROKER_PLATFORMS),
  account_type: z.enum(ACCOUNT_TYPES),
  currency: z.enum(CURRENCIES),
  initial_balance: decimal,
  current_balance: decimal,
  server: z.string().nullable(),
  external_account_id: z.string().nullable(),
  sync_status: z.enum(SYNC_STATUSES),
  last_sync_at: z.string().nullable(),
  last_sync_error: z.string().nullable(),
  has_credentials: z.boolean(),
  created_at: z.string(),
});
export type Account = z.infer<typeof accountSchema>;

export const currencyTotalSchema = z.object({
  currency: z.string(),
  initial_balance: decimal,
  current_balance: decimal,
  pnl: decimal,
});
export type CurrencyTotal = z.infer<typeof currencyTotalSchema>;

export const portfolioSchema = z.object({
  account_count: z.number(),
  accounts: z.array(accountSchema),
  totals_by_currency: z.array(currencyTotalSchema),
});
export type Portfolio = z.infer<typeof portfolioSchema>;

// --- Form schemas -----------------------------------------------------------

export const createAccountSchema = z.object({
  name: z.string().min(1, "Name is required").max(255),
  platform: z.enum(BROKER_PLATFORMS),
  account_type: z.enum(ACCOUNT_TYPES).default("live"),
  currency: z.enum(CURRENCIES).default("USD"),
  initial_balance: z.coerce.number().min(0, "Must be zero or more").default(0),
  server: z.string().max(128).optional().or(z.literal("")),
  external_account_id: z.string().max(128).optional().or(z.literal("")),
});
export type CreateAccountInput = z.infer<typeof createAccountSchema>;

export const updateAccountSchema = z.object({
  name: z.string().min(1, "Name is required").max(255),
  account_type: z.enum(ACCOUNT_TYPES),
  currency: z.enum(CURRENCIES),
  current_balance: z.coerce.number().optional(),
  server: z.string().max(128).optional().or(z.literal("")),
});
export type UpdateAccountInput = z.infer<typeof updateAccountSchema>;

/** Broker credentials — free-form key/value pairs, replaced wholesale. */
export type CredentialsInput = Record<string, string>;
