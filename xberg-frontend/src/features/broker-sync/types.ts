/**
 * Broker-sync DTOs + Zod schemas — mirror the backend contract
 * (`modules/broker_sync/presentation/v1/schemas.py`). Health strings come from
 * the sync service's rolling health: "healthy" | "degraded" | "down". Job
 * status: "pending" | "running" | "success" | "failed".
 */
import { z } from "zod";

export const connectionSchema = z.object({
  id: z.string().uuid(),
  account_id: z.string().uuid(),
  platform: z.string(),
  health: z.string(),
  enabled: z.boolean(),
  poll_interval_seconds: z.number(),
  consecutive_failures: z.number(),
  last_success_at: z.string().nullable(),
  last_failure_at: z.string().nullable(),
});
export type Connection = z.infer<typeof connectionSchema>;

export const syncJobSchema = z.object({
  id: z.string().uuid(),
  connection_id: z.string().uuid(),
  status: z.string(),
  started_at: z.string().nullable(),
  finished_at: z.string().nullable(),
  trades_created: z.number(),
  trades_updated: z.number(),
  error: z.string().nullable(),
  created_at: z.string(),
});
export type SyncJob = z.infer<typeof syncJobSchema>;

export const syncTriggeredSchema = z.object({
  connection_id: z.string().uuid(),
  enqueued: z.boolean(),
  task_id: z.string().nullable(),
});
export type SyncTriggered = z.infer<typeof syncTriggeredSchema>;
