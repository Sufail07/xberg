/**
 * Server-side FastAPI fetch. Runs in route handlers, server components, and
 * layouts — the trusted side of the BFF. Talks DIRECTLY to FastAPI (not the
 * same-origin proxy) and attaches the access token from the httpOnly cookie.
 *
 * This is the primitive the `app/api/*` route handlers build on. It never runs
 * in the browser.
 */
import "server-only";
import { cookies } from "next/headers";
import { serverEnv } from "@/config";
import { ACCESS_COOKIE } from "@/lib/auth/cookies";
import { ApiError, normalizeApiError } from "./errors";

export interface ServerFetchOptions extends Omit<RequestInit, "body"> {
  /** Auto-JSON-serialised when a plain object; passed through otherwise. */
  body?: unknown;
  /** Attach the access-token cookie as a Bearer header (default: true). */
  auth?: boolean;
  /** Path relative to the FastAPI /api/v1 root, e.g. "/auth/login". */
  path: string;
}

/**
 * Perform a server→FastAPI request and return parsed JSON of type T.
 * Throws a normalised {@link ApiError} on non-2xx.
 */
export async function serverFetch<T>(opts: ServerFetchOptions): Promise<T> {
  const { path, body, auth = true, headers, ...init } = opts;
  const { apiV1Url } = serverEnv();

  const finalHeaders = new Headers(headers);
  if (!finalHeaders.has("Content-Type") && body !== undefined) {
    finalHeaders.set("Content-Type", "application/json");
  }

  if (auth) {
    const token = (await cookies()).get(ACCESS_COOKIE)?.value;
    if (token) finalHeaders.set("Authorization", `Bearer ${token}`);
  }

  const url = `${apiV1Url}${path.startsWith("/") ? path : `/${path}`}`;

  let res: Response;
  try {
    res = await fetch(url, {
      ...init,
      headers: finalHeaders,
      body:
        body === undefined
          ? undefined
          : typeof body === "string" || body instanceof FormData
            ? (body as BodyInit)
            : JSON.stringify(body),
      cache: init.cache ?? "no-store",
    });
  } catch {
    throw new ApiError({
      status: 0,
      message: "Could not reach the server. Please try again shortly.",
    });
  }

  const isJson = res.headers
    .get("content-type")
    ?.includes("application/json");
  const payload = isJson
    ? await res.json().catch(() => null)
    : await res.text().catch(() => null);

  if (!res.ok) throw normalizeApiError(res.status, payload);
  return payload as T;
}
