/**
 * Auth hooks built on TanStack Query. Mutations drive the auth forms; the
 * session query hydrates the shell. On login/logout we reset the query cache so
 * no previous user's data lingers.
 */
"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { queryKeys } from "@/lib/query/keys";
import { ApiError } from "@/lib/api/errors";
import { authApi } from "./api";
import type { User } from "./types";

/**
 * Current-session query. Used by the shell to render the user and by client
 * guards. Returns `null` (not an error) when unauthenticated so consumers can
 * branch cleanly.
 */
export function useSession(options?: { enabled?: boolean }) {
  return useQuery<User | null>({
    queryKey: queryKeys.auth.me(),
    queryFn: async () => {
      try {
        return await authApi.me();
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) return null;
        throw err;
      }
    },
    staleTime: 60_000,
    enabled: options?.enabled ?? true,
  });
}

export function useLogin() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: authApi.login,
    onSuccess: (user) => {
      qc.setQueryData(queryKeys.auth.me(), user);
    },
  });
}

export function useRegister() {
  return useMutation({ mutationFn: authApi.register });
}

export function useVerifyEmail() {
  return useMutation({ mutationFn: authApi.verifyEmail });
}

export function useResendVerification() {
  return useMutation({ mutationFn: authApi.resendVerification });
}

export function useForgotPassword() {
  return useMutation({ mutationFn: authApi.forgotPassword });
}

export function useResetPassword() {
  return useMutation({ mutationFn: authApi.resetPassword });
}

export function useLogout() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: authApi.logout,
    // Clear all cached data regardless of the API outcome; the cookies are
    // gone either way once the BFF responds.
    onSettled: () => {
      qc.clear();
    },
  });
}
