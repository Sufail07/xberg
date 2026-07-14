/**
 * CSV-import hooks. Upload/mapping/commit are mutations; commit invalidates
 * trades + analytics + portfolio (new trades land) and the batches list.
 */
"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { queryKeys } from "@/lib/query/keys";
import { csvImportApi } from "./api";
import type { BatchPreview, BatchSummary, CommitResult, Template } from "./types";

export function useTemplates() {
  return useQuery<Template[]>({
    queryKey: queryKeys.csvImport.templates(),
    queryFn: csvImportApi.templates,
    staleTime: 5 * 60 * 1000, // templates are static
  });
}

export function useBatches() {
  return useQuery<BatchSummary[]>({
    queryKey: queryKeys.csvImport.batches(),
    queryFn: csvImportApi.listBatches,
  });
}

export function useUploadCsv() {
  const qc = useQueryClient();
  return useMutation<BatchPreview, unknown, { accountId: string; file: File; brokerTemplate?: string }>({
    mutationFn: (vars) => csvImportApi.upload(vars),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.csvImport.batches() }),
  });
}

export function useUpdateMapping() {
  return useMutation<BatchPreview, unknown, { batchId: string; columnMapping: Record<string, string> }>({
    mutationFn: (vars) => csvImportApi.updateMapping(vars.batchId, vars.columnMapping),
  });
}

export function useCommitBatch() {
  const qc = useQueryClient();
  return useMutation<CommitResult, unknown, string>({
    mutationFn: (batchId) => csvImportApi.commit(batchId),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.csvImport.batches() });
      qc.invalidateQueries({ queryKey: queryKeys.trades.all() });
      qc.invalidateQueries({ queryKey: queryKeys.analytics.overview() });
      qc.invalidateQueries({ queryKey: queryKeys.tradingAccounts.portfolio() });
    },
  });
}
