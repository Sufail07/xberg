/**
 * Display formatters. All monetary/statistical output is rendered with
 * tabular figures at the component level (`.tabular-nums`); these helpers only
 * produce the string.
 */

const DEFAULT_LOCALE = "en-US";

/** Currency, e.g. formatMoney(2451.7) -> "$2,451.70". */
export function formatMoney(
  value: number | null | undefined,
  currency = "USD",
  opts: { compact?: boolean; signed?: boolean } = {},
): string {
  if (value == null || Number.isNaN(value)) return "—";
  const formatted = new Intl.NumberFormat(DEFAULT_LOCALE, {
    style: "currency",
    currency,
    notation: opts.compact ? "compact" : "standard",
    minimumFractionDigits: opts.compact ? 0 : 2,
    maximumFractionDigits: 2,
  }).format(value);
  return opts.signed && value > 0 ? `+${formatted}` : formatted;
}

/** Percentage from a whole-number percent, e.g. formatPercent(68.75) -> "68.75%". */
export function formatPercent(
  value: number | null | undefined,
  fractionDigits = 2,
  opts: { signed?: boolean } = {},
): string {
  if (value == null || Number.isNaN(value)) return "—";
  const formatted = new Intl.NumberFormat(DEFAULT_LOCALE, {
    minimumFractionDigits: fractionDigits,
    maximumFractionDigits: fractionDigits,
  }).format(value);
  return `${opts.signed && value > 0 ? "+" : ""}${formatted}%`;
}

/** Plain number with grouping, e.g. formatNumber(1234) -> "1,234". */
export function formatNumber(
  value: number | null | undefined,
  fractionDigits = 0,
): string {
  if (value == null || Number.isNaN(value)) return "—";
  return new Intl.NumberFormat(DEFAULT_LOCALE, {
    minimumFractionDigits: fractionDigits,
    maximumFractionDigits: fractionDigits,
  }).format(value);
}

/** R-multiple, e.g. formatRatio(0.63) -> "0.63". */
export function formatRatio(value: number | null | undefined): string {
  if (value == null || Number.isNaN(value)) return "—";
  return value.toFixed(2);
}

/** Semantic P&L direction for colour classes. */
export function pnlTone(value: number | null | undefined): "profit" | "loss" | "flat" {
  if (value == null || Number.isNaN(value) || value === 0) return "flat";
  return value > 0 ? "profit" : "loss";
}

const DATE_TIME = new Intl.DateTimeFormat(DEFAULT_LOCALE, {
  month: "short",
  day: "numeric",
  hour: "numeric",
  minute: "2-digit",
});

const DATE_ONLY = new Intl.DateTimeFormat(DEFAULT_LOCALE, {
  month: "short",
  day: "numeric",
  year: "numeric",
});

/** Short date-time, e.g. "Jul 12, 3:45 PM". Returns "—" for nullish input. */
export function formatDateTime(value: string | null | undefined): string {
  if (!value) return "—";
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? "—" : DATE_TIME.format(d);
}

/** Short date, e.g. "Jul 12, 2026". */
export function formatDate(value: string | null | undefined): string {
  if (!value) return "—";
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? "—" : DATE_ONLY.format(d);
}

/** Compact hold duration from seconds, e.g. "1h 30m", "45s", "2d 3h". */
export function formatDuration(seconds: number | null | undefined): string {
  if (seconds == null || Number.isNaN(seconds) || seconds < 0) return "—";
  const s = Math.floor(seconds);
  if (s < 60) return `${s}s`;
  const m = Math.floor(s / 60);
  if (m < 60) return `${m}m`;
  const h = Math.floor(m / 60);
  if (h < 24) return `${h}h ${m % 60}m`;
  const d = Math.floor(h / 24);
  return `${d}d ${h % 24}h`;
}
