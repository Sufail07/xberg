/**
 * CSV-import API. The upload is multipart/form-data: we build a FormData and
 * pass an explicit undefined Content-Type so the browser sets the multipart
 * boundary itself (the shared axios instance defaults to application/json). The
 * BFF proxy forwards the raw body + content-type header untouched.
 */
"use client";

import { apiClient, http } from "@/lib/api/client";
import {
  batchPreviewSchema,
  batchSummarySchema,
  commitResultSchema,
  templateSchema,
  type BatchPreview,
  type BatchSummary,
  type CommitResult,
  type Template,
} from "./types";

const BASE = "/csv-import";

export const csvImportApi = {
  async templates(): Promise<Template[]> {
    const data = await http.get<unknown[]>(`${BASE}/templates`);
    return data.map((t) => templateSchema.parse(t));
  },

  async upload(params: {
    accountId: string;
    file: File;
    brokerTemplate?: string;
  }): Promise<BatchPreview> {
    const form = new FormData();
    form.append("account_id", params.accountId);
    form.append("file", params.file);
    if (params.brokerTemplate) form.append("broker_template", params.brokerTemplate);

    const res = await apiClient.post<unknown>(`${BASE}/upload`, form, {
      // Delete the JSON default (axios removes a header when set to null) so the
      // browser sets multipart/form-data with the correct boundary itself.
      headers: { "Content-Type": null },
    });
    return batchPreviewSchema.parse(res.data);
  },

  async listBatches(): Promise<BatchSummary[]> {
    const data = await http.get<unknown[]>(`${BASE}/batches`);
    return data.map((b) => batchSummarySchema.parse(b));
  },

  async getBatch(batchId: string): Promise<BatchPreview> {
    return batchPreviewSchema.parse(await http.get<unknown>(`${BASE}/batches/${batchId}`));
  },

  async updateMapping(batchId: string, columnMapping: Record<string, string>): Promise<BatchPreview> {
    return batchPreviewSchema.parse(
      await http.put<unknown>(`${BASE}/batches/${batchId}/mapping`, { column_mapping: columnMapping }),
    );
  },

  async commit(batchId: string): Promise<CommitResult> {
    return commitResultSchema.parse(
      await http.post<unknown>(`${BASE}/batches/${batchId}/commit`),
    );
  },
};
