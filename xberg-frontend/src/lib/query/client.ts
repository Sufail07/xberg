import { QueryClient, isServer } from "@tanstack/react-query";
import { ApiError } from "@/lib/api/errors";

/**
 * Build a QueryClient with app-wide defaults. Auth failures (401/403) are not
 * worth retrying — they need a re-login, not another attempt.
 */
export function makeQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: 30_000,
        gcTime: 5 * 60_000,
        refetchOnWindowFocus: false,
        retry: (failureCount, error) => {
          if (error instanceof ApiError && [401, 403, 404].includes(error.status)) {
            return false;
          }
          return failureCount < 2;
        },
      },
      mutations: { retry: false },
    },
  });
}

let browserQueryClient: QueryClient | undefined;

/**
 * One client per browser session; a fresh client per server render. Prevents
 * request waterfalls from leaking state across users on the server.
 */
export function getQueryClient(): QueryClient {
  if (isServer) return makeQueryClient();
  if (!browserQueryClient) browserQueryClient = makeQueryClient();
  return browserQueryClient;
}
