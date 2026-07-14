/**
 * Trading-accounts hooks (TanStack Query). Mutations invalidate both the
 * account list and the portfolio summary (and the dashboard's analytics
 * overview, since a new account can change headline stats).
 */
"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { queryKeys } from "@/lib/query/keys";
import { accountsApi } from "./api";
import type {
  Account,
  CreateAccountInput,
  CredentialsInput,
  Portfolio,
  UpdateAccountInput,
} from "./types";

export function useAccounts() {
  return useQuery<Account[]>({
    queryKey: queryKeys.tradingAccounts.list(),
    queryFn: accountsApi.list,
  });
}

export function usePortfolio() {
  return useQuery<Portfolio>({
    queryKey: queryKeys.tradingAccounts.portfolio(),
    queryFn: accountsApi.portfolio,
  });
}

function useInvalidateAccounts() {
  const qc = useQueryClient();
  return () => {
    qc.invalidateQueries({ queryKey: queryKeys.tradingAccounts.all() });
    qc.invalidateQueries({ queryKey: queryKeys.analytics.overview() });
  };
}

export function useCreateAccount() {
  const invalidate = useInvalidateAccounts();
  return useMutation({
    mutationFn: (vars: { input: CreateAccountInput; credentials?: CredentialsInput }) =>
      accountsApi.create(vars.input, vars.credentials),
    onSuccess: invalidate,
  });
}

export function useUpdateAccount() {
  const invalidate = useInvalidateAccounts();
  return useMutation({
    mutationFn: (vars: { id: string; input: UpdateAccountInput }) =>
      accountsApi.update(vars.id, vars.input),
    onSuccess: invalidate,
  });
}

export function useUpdateCredentials() {
  const invalidate = useInvalidateAccounts();
  return useMutation({
    mutationFn: (vars: { id: string; credentials: CredentialsInput }) =>
      accountsApi.updateCredentials(vars.id, vars.credentials),
    onSuccess: invalidate,
  });
}

export function useDeleteAccount() {
  const invalidate = useInvalidateAccounts();
  return useMutation({
    mutationFn: (id: string) => accountsApi.remove(id),
    onSuccess: invalidate,
  });
}
