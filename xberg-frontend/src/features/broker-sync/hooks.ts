"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { queryKeys } from "@/lib/query/keys";
import { brokerSyncApi } from "./api";
import type { Connection, SyncJob, SyncTriggered } from "./types";

export function useConnections() {
  return useQuery<Connection[]>({
    queryKey: queryKeys.brokerSync.connections(),
    queryFn: brokerSyncApi.listConnections,
  });
}

export function useSyncJobs(connectionId: string | null) {
  return useQuery<SyncJob[]>({
    queryKey: queryKeys.brokerSync.jobs(connectionId),
    queryFn: () => brokerSyncApi.listJobs(connectionId!),
    enabled: !!connectionId,
  });
}

export function useSetConnectionEnabled() {
  const qc = useQueryClient();
  return useMutation<Connection, unknown, { id: string; enabled: boolean }>({
    mutationFn: (vars) => brokerSyncApi.setEnabled(vars.id, vars.enabled),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.brokerSync.connections() }),
  });
}

export function useTriggerSync() {
  const qc = useQueryClient();
  return useMutation<SyncTriggered, unknown, string>({
    mutationFn: (id) => brokerSyncApi.triggerSync(id),
    onSuccess: (_data, id) => {
      qc.invalidateQueries({ queryKey: queryKeys.brokerSync.connections() });
      qc.invalidateQueries({ queryKey: queryKeys.brokerSync.jobs(id) });
    },
  });
}
