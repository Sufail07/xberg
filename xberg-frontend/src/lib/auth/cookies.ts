/**
 * Cookie names and options for the BFF session.
 *
 * The browser never sees these values in JS: tokens live only in httpOnly
 * cookies that Next route handlers set/read. FastAPI returns the tokens in the
 * JSON *body*; the BFF is responsible for moving them into cookies.
 */
import type { NextResponse } from "next/server";

export const ACCESS_COOKIE = "xb_access";
export const REFRESH_COOKIE = "xb_refresh";

/** Shape of the token pair FastAPI returns in the login/refresh body. */
export interface TokenPair {
  access_token: string;
  refresh_token: string;
  /** Access-token lifetime in seconds, when provided by the backend. */
  expires_in?: number;
  token_type?: string;
}

const isProd = process.env.NODE_ENV === "production";

/** Base attributes shared by both session cookies. */
function baseCookie(maxAge: number) {
  return {
    httpOnly: true,
    secure: isProd,
    sameSite: "lax" as const,
    path: "/",
    maxAge,
  };
}

// Sensible defaults; overridden by `expires_in` / backend refresh TTL later.
const ACCESS_MAX_AGE = 60 * 15; // 15 minutes
const REFRESH_MAX_AGE = 60 * 60 * 24 * 30; // 30 days

/** Write both session cookies onto an outgoing route-handler response. */
export function setSessionCookies(res: NextResponse, tokens: TokenPair): void {
  res.cookies.set(
    ACCESS_COOKIE,
    tokens.access_token,
    baseCookie(tokens.expires_in ?? ACCESS_MAX_AGE),
  );
  res.cookies.set(
    REFRESH_COOKIE,
    tokens.refresh_token,
    baseCookie(REFRESH_MAX_AGE),
  );
}

/** Clear both session cookies (logout / failed refresh). */
export function clearSessionCookies(res: NextResponse): void {
  for (const name of [ACCESS_COOKIE, REFRESH_COOKIE]) {
    res.cookies.set(name, "", { ...baseCookie(0), maxAge: 0 });
  }
}
