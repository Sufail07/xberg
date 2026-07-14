/**
 * Trading-accounts API — same-origin BFF calls to `/api/trading-accounts`.
 * Responses are validated against the mirror schemas so a contract drift
 * surfaces immediately in dev.
 */
"use client";

import { http } from "@/lib/api/client";
import {
  accountSchema,
  portfolioSchema,
  type Account,
  type CreateAccountInput,
  type CredentialsInput,
  type Portfolio,
  type UpdateAccountInput,
} from "./types";

const BASE = "/trading-accounts";

/** Drop empty-string optionals so we send null-ish fields as omitted. */
function clean<T extends Record<string, unknown>>(obj: T): Partial<T> {
  const out: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(obj)) {
    if (v !== "" && v !== undefined) out[k] = v;
  }
  return out as Partial<T>;
}

export const accountsApi = {
  async list(): Promise<Account[]> {
    const data = await http.get<unknown[]>(BASE);
    return data.map((a) => accountSchema.parse(a));
  },

  async portfolio(): Promise<Portfolio> {
    return portfolioSchema.parse(await http.get<unknown>(`${BASE}/portfolio`));
  },

  async get(id: string): Promise<Account> {
    return accountSchema.parse(await http.get<unknown>(`${BASE}/${id}`));
  },

  /** Create. `credentials` is only sent for syncable platforms (see UI gate). */
  async create(
    input: CreateAccountInput,
    credentials?: CredentialsInput,
  ): Promise<Account> {
    const body = clean({ ...input });
    if (credentials && Object.keys(credentials).length) {
      (body as Record<string, unknown>).credentials = credentials;
    }
    return accountSchema.parse(await http.post<unknown>(BASE, body));
  },

  async update(id: string, input: UpdateAccountInput): Promise<Account> {
    return accountSchema.parse(
      await http.patch<unknown>(`${BASE}/${id}`, clean({ ...input })),
    );
  },

  /** Replace broker credentials wholesale (write-only endpoint). */
  async updateCredentials(
    id: string,
    credentials: CredentialsInput,
  ): Promise<Account> {
    return accountSchema.parse(
      await http.put<unknown>(`${BASE}/${id}/credentials`, { credentials }),
    );
  },

  async remove(id: string): Promise<{ message: string }> {
    return http.delete<{ message: string }>(`${BASE}/${id}`);
  },
};
