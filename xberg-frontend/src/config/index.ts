/**
 * Centralised runtime configuration.
 *
 * Two audiences:
 *  - `env` (public): safe values inlined into the browser bundle. Only read
 *    `NEXT_PUBLIC_*` here.
 *  - `serverEnv`: server-only values (never sent to the browser). Read lazily
 *    so importing this module in a client component doesn't blow up.
 *
 * BFF note: the browser NEVER calls FastAPI directly. It talks to same-origin
 * `/api/*`, which Next route handlers proxy to `serverEnv.apiBaseUrl` while
 * injecting the httpOnly-cookie access token. See `lib/api/*`.
 */

export const env = {
  appName: process.env.NEXT_PUBLIC_APP_NAME ?? "Xberg",
  environment: process.env.NEXT_PUBLIC_ENV ?? "local",
  googleClientId: process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID ?? "",
  /** Same-origin base the browser uses for all data calls (the BFF). */
  apiBasePath: "/api",
} as const;

/**
 * Server-only config. Call inside route handlers / server components only.
 * Falls back to the public URL so a single-value local setup still works.
 */
export function serverEnv() {
  const apiBaseUrl =
    process.env.API_BASE_URL ??
    process.env.NEXT_PUBLIC_API_URL ??
    "http://localhost:8000";

  return {
    /** FastAPI origin, e.g. http://localhost:8000 */
    apiBaseUrl: apiBaseUrl.replace(/\/$/, ""),
    /** Versioned API root the BFF proxies to. */
    apiV1Url: `${apiBaseUrl.replace(/\/$/, "")}/api/v1`,
  } as const;
}
