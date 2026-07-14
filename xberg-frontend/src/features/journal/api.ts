/**
 * Journal + tags API. Journal endpoints are nested under a trade
 * (`/trades/{id}/journal`, `/trades/{id}/tags`); the tag library is top-level
 * (`/tags`). Screenshot upload is a two-step presigned flow: request a PUT URL,
 * then upload the binary direct to storage (bypassing the API/BFF).
 */
"use client";

import { http } from "@/lib/api/client";
import {
  journalSchema,
  screenshotUploadSchema,
  tagSchema,
  type CreateTagPayload,
  type Journal,
  type ScreenshotUpload,
  type Tag,
  type UpsertJournalInput,
} from "./types";

export const journalApi = {
  async get(tradeId: string): Promise<Journal> {
    return journalSchema.parse(await http.get<unknown>(`/trades/${tradeId}/journal`));
  },

  async upsert(tradeId: string, input: UpsertJournalInput): Promise<Journal> {
    return journalSchema.parse(
      await http.put<unknown>(`/trades/${tradeId}/journal`, input),
    );
  },

  async requestScreenshotUrl(
    tradeId: string,
    filename: string,
    contentType?: string,
  ): Promise<ScreenshotUpload> {
    return screenshotUploadSchema.parse(
      await http.post<unknown>(`/trades/${tradeId}/journal/screenshots/upload-url`, {
        filename,
        content_type: contentType,
      }),
    );
  },

  async getTradeTags(tradeId: string): Promise<Tag[]> {
    const data = await http.get<unknown[]>(`/trades/${tradeId}/tags`);
    return data.map((t) => tagSchema.parse(t));
  },

  async setTradeTags(tradeId: string, tagIds: string[]): Promise<Tag[]> {
    const data = await http.put<unknown[]>(`/trades/${tradeId}/tags`, { tag_ids: tagIds });
    return data.map((t) => tagSchema.parse(t));
  },

  // --- Tag library (top-level /tags) ---------------------------------------
  async listTags(): Promise<Tag[]> {
    const data = await http.get<unknown[]>(`/tags`);
    return data.map((t) => tagSchema.parse(t));
  },

  async createTag(input: CreateTagPayload): Promise<Tag> {
    return tagSchema.parse(await http.post<unknown>(`/tags`, input));
  },

  async deleteTag(id: string): Promise<{ message: string }> {
    return http.delete<{ message: string }>(`/tags/${id}`);
  },
};

/**
 * Upload a screenshot: request a presigned PUT then send the binary direct to
 * storage. Uses a bare fetch (NOT the BFF) because the URL is a full storage
 * endpoint with its own auth in the query string.
 */
export async function uploadScreenshot(
  tradeId: string,
  file: File,
): Promise<string> {
  const { key, upload_url } = await journalApi.requestScreenshotUrl(
    tradeId,
    file.name,
    file.type,
  );
  const res = await fetch(upload_url, {
    method: "PUT",
    body: file,
    headers: file.type ? { "Content-Type": file.type } : undefined,
  });
  if (!res.ok) {
    throw new Error(`Screenshot upload failed (${res.status})`);
  }
  return key;
}
