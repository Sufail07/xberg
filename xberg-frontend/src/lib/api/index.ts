/**
 * Universal exports only. Import the transport you need explicitly:
 *   - browser:  `@/lib/api/client`  (http / apiClient)
 *   - server:   `@/lib/api/server`  (serverFetch)
 * Mixing them in one barrel would drag `server-only` into client bundles.
 */
export { ApiError, normalizeApiError } from "./errors";
export type { ApiErrorShape } from "./errors";
