"use client";

import { http } from "@/lib/api/client";
import {
  connectionSchema,
  syncJobSchema,
  syncTriggeredSchema,
  type Connection,
  type SyncJob,
  type SyncTriggered,
} from "./types";

const BASE = "/broker-sync";

export const brokerSyncApi = {
  async listConnections(): Promise<Connection[]> {
    const data = await http.get<unknown[]>(`${BASE}/connections`);
    return data.map((c) => connectionSchema.parse(c));
  },

  async getConnection(id: string): Promise<Connection> {
    return connectionSchema.parse(await http.get<unknown>(`${BASE}/connections/${id}`));
  },

  async setEnabled(id: string, enabled: boolean): Promise<Connection> {
    return connectionSchema.parse(
      await http.put<unknown>(`${BASE}/connections/${id}/enabled`, { enabled }),
    );
  },

  async triggerSync(id: string): Promise<SyncTriggered> {
    return syncTriggeredSchema.parse(await http.post<unknown>(`${BASE}/connections/${id}/sync`));
  },

  async listJobs(id: string): Promise<SyncJob[]> {
    const data = await http.get<unknown[]>(`${BASE}/connections/${id}/jobs`);
    return data.map((j) => syncJobSchema.parse(j));
  },
};
