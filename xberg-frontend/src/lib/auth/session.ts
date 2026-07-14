/**
 * Server-side session reads. Use in server components, route handlers, and
 * layouts to check auth state from the httpOnly cookies.
 */
import { cookies } from "next/headers";
import { ACCESS_COOKIE, REFRESH_COOKIE } from "./cookies";

/** The current access token, if any (server context only). */
export async function getAccessToken(): Promise<string | undefined> {
  const store = await cookies();
  return store.get(ACCESS_COOKIE)?.value || undefined;
}

/** Whether a refresh token is present — i.e. the session can be revived. */
export async function hasRefreshToken(): Promise<boolean> {
  const store = await cookies();
  return Boolean(store.get(REFRESH_COOKIE)?.value);
}

/**
 * Best-effort "is the user logged in" for gating server-rendered UI.
 * A present access *or* refresh cookie counts; the BFF refreshes on demand.
 */
export async function hasSession(): Promise<boolean> {
  const store = await cookies();
  return Boolean(
    store.get(ACCESS_COOKIE)?.value || store.get(REFRESH_COOKIE)?.value,
  );
}
