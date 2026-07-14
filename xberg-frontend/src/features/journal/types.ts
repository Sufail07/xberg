/**
 * Journal DTOs + Zod schemas — mirror the backend contract
 * (`modules/journal/presentation/v1/schemas.py`). One journal entry per trade;
 * screenshots are object keys uploaded direct-to-storage via presigned PUT and
 * returned as {key, url} on read. Tags are a user-level library.
 */
import { z } from "zod";

export const confluenceSchema = z.object({
  key: z.string(),
  met: z.boolean(),
});
export type Confluence = z.infer<typeof confluenceSchema>;

export const screenshotSchema = z.object({
  key: z.string(),
  url: z.string(),
});
export type Screenshot = z.infer<typeof screenshotSchema>;

export const journalSchema = z.object({
  id: z.string().uuid(),
  trade_id: z.string().uuid(),
  notes: z.string().nullable(),
  emotion: z.string().nullable(),
  market_condition: z.string().nullable(),
  rating: z.number().nullable(),
  // Backend types confluences as list[dict]; normalise to {key,met}.
  confluences_met: z.array(confluenceSchema).catch([]),
  tradingview_url: z.string().nullable(),
  screenshots: z.array(screenshotSchema),
  created_at: z.string().nullable(),
  updated_at: z.string().nullable(),
});
export type Journal = z.infer<typeof journalSchema>;

export const tagSchema = z.object({
  id: z.string().uuid(),
  name: z.string(),
  category: z.string().nullable(),
  color: z.string(),
});
export type Tag = z.infer<typeof tagSchema>;

export const screenshotUploadSchema = z.object({
  key: z.string(),
  upload_url: z.string(),
  expires_in: z.number(),
});
export type ScreenshotUpload = z.infer<typeof screenshotUploadSchema>;

// --- Inputs -----------------------------------------------------------------

/** Curated emotion options. Backend stores a free string (max 50). */
export const EMOTIONS = [
  "calm",
  "confident",
  "disciplined",
  "anxious",
  "fearful",
  "greedy",
  "impatient",
  "revenge",
  "fomo",
  "bored",
] as const;

export const MARKET_CONDITIONS = [
  "trending",
  "ranging",
  "volatile",
  "quiet",
  "news",
] as const;

export const upsertJournalSchema = z.object({
  notes: z.string().max(8192).optional(),
  emotion: z.string().max(50).optional(),
  market_condition: z.string().max(50).optional(),
  rating: z.number().int().min(1).max(5).nullable().optional(),
  confluences_met: z.array(confluenceSchema).optional(),
  tradingview_url: z.string().max(1024).optional(),
  screenshot_keys: z.array(z.string()).max(20).optional(),
});
export type UpsertJournalInput = z.infer<typeof upsertJournalSchema>;

export const createTagSchema = z.object({
  name: z.string().min(1, "Required").max(100),
  category: z.string().max(50).optional(),
  color: z
    .string()
    .regex(/^#[0-9a-fA-F]{6}$/, "Use a hex colour like #3b82f6")
    .default("#3b82f6"),
});
export type CreateTagInput = z.input<typeof createTagSchema>;
export type CreateTagPayload = z.output<typeof createTagSchema>;
