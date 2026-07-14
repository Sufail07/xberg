/**
 * BFF core — the trusted proxy layer. Lives server-side only.
 *
 * Responsibilities:
 *  - forward same-origin `/api/*` calls to FastAPI with the access-token cookie
 *    as a Bearer header;
 *  - on a 401, perform a SINGLE-FLIGHT refresh (rotating refresh token) shared
 *    across concurrent requests, then replay the original request once;
 *  - move rotated tokens into httpOnly cookies on the outgoing response, and
 *    clear them when the session is truly dead.
 */
import "server-only";
import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { serverEnv } from "@/config";
import {
  ACCESS_COOKIE,
  REFRESH_COOKIE,
  setSessionCookies,
  clearSessionCookies,
  type TokenPair,
} from "@/lib/auth/cookies";
import { ApiError } from "./errors";

/** Read a JSON body, or return null (handlers treat null as "no body"). */
export async function readJson(req: Request): Promise<unknown> {
  try {
    return await req.json();
  } catch {
    return null;
  }
}

/** Render an ApiError (or unknown throwable) as the backend error envelope. */
export function errorResponse(err: unknown, fallback = "Request failed."): NextResponse {
  if (err instanceof ApiError) {
    return NextResponse.json(
      {
        error: {
          code: err.code ?? "error",
          message: err.message,
          details: err.details ?? {},
        },
      },
      { status: err.status || 500 },
    );
  }
  return NextResponse.json(
    { error: { code: "error", message: fallback } },
    { status: 500 },
  );
}

/** Hop-by-hop / host headers we must not forward upstream or back down. */
const STRIP_REQUEST_HEADERS = new Set([
  "host",
  "connection",
  "content-length",
  "cookie",
  "accept-encoding",
]);
const STRIP_RESPONSE_HEADERS = new Set([
  "content-encoding",
  "content-length",
  "transfer-encoding",
  "connection",
]);

function backendUrl(path: string, search = ""): string {
  const { apiV1Url } = serverEnv();
  const p = path.startsWith("/") ? path : `/${path}`;
  return `${apiV1Url}${p}${search}`;
}

// --- Single-flight refresh --------------------------------------------------

let inflightRefresh: Promise<TokenPair | null> | null = null;

/** Exchange the refresh cookie for a new token pair. Rotating: one at a time. */
async function refreshTokens(refreshToken: string): Promise<TokenPair | null> {
  try {
    const res = await fetch(backendUrl("/auth/refresh"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
      cache: "no-store",
    });
    if (!res.ok) return null;
    const data = (await res.json()) as TokenPair;
    return data;
  } catch {
    return null;
  }
}

/**
 * Refresh the session at most once concurrently. All requests that see a 401 in
 * the same tick await the same rotation, avoiding token-rotation races.
 */
export async function refreshSession(): Promise<TokenPair | null> {
  const store = await cookies();
  const refreshToken = store.get(REFRESH_COOKIE)?.value;
  if (!refreshToken) return null;

  if (!inflightRefresh) {
    inflightRefresh = refreshTokens(refreshToken).finally(() => {
      inflightRefresh = null;
    });
  }
  return inflightRefresh;
}

// --- Generic proxy ----------------------------------------------------------

function buildRequestHeaders(src: Headers, accessToken?: string): Headers {
  const out = new Headers();
  src.forEach((value, key) => {
    if (!STRIP_REQUEST_HEADERS.has(key.toLowerCase())) out.set(key, value);
  });
  if (accessToken) out.set("Authorization", `Bearer ${accessToken}`);
  return out;
}

function buildResponse(upstream: Response, body: ArrayBuffer): NextResponse {
  const headers = new Headers();
  upstream.headers.forEach((value, key) => {
    if (!STRIP_RESPONSE_HEADERS.has(key.toLowerCase())) headers.set(key, value);
  });
  return new NextResponse(body, { status: upstream.status, headers });
}

/**
 * Proxy an incoming same-origin API request to FastAPI, refreshing once on 401.
 * `path` is relative to the FastAPI /api/v1 root (e.g. "/trades").
 */
export async function proxyApi(
  req: Request,
  path: string,
): Promise<NextResponse> {
  const store = await cookies();
  const accessToken = store.get(ACCESS_COOKIE)?.value;
  const search = new URL(req.url).search;

  // Buffer the body once so we can replay the request after a refresh.
  const rawBody =
    req.method === "GET" || req.method === "HEAD"
      ? undefined
      : await req.arrayBuffer();

  const send = (token?: string) =>
    fetch(backendUrl(path, search), {
      method: req.method,
      headers: buildRequestHeaders(req.headers, token),
      body: rawBody,
      cache: "no-store",
      redirect: "manual",
    });

  let upstream: Response;
  try {
    upstream = await send(accessToken);
  } catch {
    return NextResponse.json(
      { error: { code: "upstream_unreachable", message: "Service unavailable." } },
      { status: 502 },
    );
  }

  let rotated: TokenPair | null = null;
  if (upstream.status === 401) {
    rotated = await refreshSession();
    if (rotated) {
      upstream = await send(rotated.access_token);
    }
  }

  const body = await upstream.arrayBuffer();
  const res = buildResponse(upstream, body);

  if (rotated) {
    setSessionCookies(res, rotated);
  } else if (upstream.status === 401) {
    // Refresh unavailable/failed and still unauthorized → session is dead.
    clearSessionCookies(res);
  }
  return res;
}
