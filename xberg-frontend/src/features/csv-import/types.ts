/**
 * CSV-import DTOs + Zod schemas — mirror the backend contract
 * (`modules/csv_import/presentation/v1/schemas.py`) and the parser's canonical
 * field list (`infrastructure/adapters/templates`). Row status strings come
 * from the staging engine: "valid" | "invalid" | "duplicate".
 */
import { z } from "zod";

/** Canonical fields a header can map to (backend CANONICAL_FIELDS). */
export const CANONICAL_FIELDS = [
  "symbol",
  "direction",
  "entry_price",
  "exit_price",
  "entry_time",
  "exit_time",
  "position_size",
  "stop_loss",
  "take_profit",
  "commission",
  "swap",
  "pnl",
  "external_trade_id",
] as const;
export type CanonicalField = (typeof CANONICAL_FIELDS)[number];

/** Fields that MUST be mapped before a batch can commit (backend REQUIRED_FIELDS). */
export const REQUIRED_FIELDS: CanonicalField[] = ["symbol", "direction", "position_size"];

export const CANONICAL_LABELS: Record<CanonicalField, string> = {
  symbol: "Symbol",
  direction: "Direction",
  entry_price: "Entry price",
  exit_price: "Exit price",
  entry_time: "Entry time",
  exit_time: "Exit time",
  position_size: "Position size",
  stop_loss: "Stop loss",
  take_profit: "Take profit",
  commission: "Commission",
  swap: "Swap",
  pnl: "P&L",
  external_trade_id: "External ID",
};

export const templateSchema = z.object({
  key: z.string(),
  label: z.string(),
});
export type Template = z.infer<typeof templateSchema>;

export const rowPreviewSchema = z.object({
  row_number: z.number(),
  normalized: z.record(z.string(), z.unknown()),
  status: z.string(),
  error: z.string().nullable(),
});
export type RowPreview = z.infer<typeof rowPreviewSchema>;

export const batchPreviewSchema = z.object({
  batch_id: z.string().uuid(),
  account_id: z.string().uuid(),
  filename: z.string(),
  status: z.string(),
  broker_template: z.string().nullable(),
  detected_headers: z.array(z.string()),
  column_mapping: z.record(z.string(), z.string()),
  total_rows: z.number(),
  valid_rows: z.number(),
  invalid_rows: z.number(),
  duplicate_rows: z.number(),
  sample: z.array(rowPreviewSchema),
});
export type BatchPreview = z.infer<typeof batchPreviewSchema>;

export const batchSummarySchema = z.object({
  id: z.string().uuid(),
  account_id: z.string().uuid(),
  filename: z.string(),
  status: z.string(),
  broker_template: z.string().nullable(),
  total_rows: z.number(),
  valid_rows: z.number(),
  duplicate_rows: z.number(),
  imported_rows: z.number(),
  created_at: z.string(),
});
export type BatchSummary = z.infer<typeof batchSummarySchema>;

export const commitResultSchema = z.object({
  batch_id: z.string().uuid(),
  imported: z.number(),
  duplicates: z.number(),
  skipped_invalid: z.number(),
});
export type CommitResult = z.infer<typeof commitResultSchema>;
