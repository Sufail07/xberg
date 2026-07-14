/**
 * Journal + tags hooks. Journal is keyed per trade; the tag library and a
 * trade's tag set are separate queries. Upsert invalidates the trade's entry.
 */
"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { queryKeys } from "@/lib/query/keys";
import { journalApi } from "./api";
import type { CreateTagPayload, Journal, Tag, UpsertJournalInput } from "./types";

export function useJournal(tradeId: string | null) {
  return useQuery<Journal>({
    queryKey: queryKeys.journal.entry(tradeId ?? ""),
    queryFn: () => journalApi.get(tradeId!),
    enabled: !!tradeId,
    // A trade with no entry yet returns 404 → treat as "no journal", don't spin.
    retry: false,
  });
}

export function useUpsertJournal(tradeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (input: UpsertJournalInput) => journalApi.upsert(tradeId, input),
    onSuccess: (data: Journal) => {
      qc.setQueryData(queryKeys.journal.entry(tradeId), data);
    },
  });
}

export function useTradeTags(tradeId: string | null) {
  return useQuery<Tag[]>({
    queryKey: [...queryKeys.journal.entry(tradeId ?? ""), "tags"],
    queryFn: () => journalApi.getTradeTags(tradeId!),
    enabled: !!tradeId,
  });
}

export function useSetTradeTags(tradeId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (tagIds: string[]) => journalApi.setTradeTags(tradeId, tagIds),
    onSuccess: (data: Tag[]) => {
      qc.setQueryData([...queryKeys.journal.entry(tradeId), "tags"], data);
    },
  });
}

// --- Tag library ------------------------------------------------------------

export function useTags() {
  return useQuery<Tag[]>({
    queryKey: queryKeys.journal.tags(),
    queryFn: journalApi.listTags,
  });
}

export function useCreateTag() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (input: CreateTagPayload) => journalApi.createTag(input),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.journal.tags() }),
  });
}

export function useDeleteTag() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => journalApi.deleteTag(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.journal.tags() }),
  });
}
