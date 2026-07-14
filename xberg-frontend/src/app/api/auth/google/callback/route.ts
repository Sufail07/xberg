/**
 * BFF: Google OAuth callback. Google redirects the browser here with `code` and
 * `state`. We validate `state` against the httpOnly cookie set at the start of
 * the flow, exchange the code for tokens via the backend (`/auth/google/token`,
 * which trusts the BFF's state validation), set the session cookies, and
 * redirect into the app. Tokens never appear in the URL or in JS.
 */
import { NextResponse } from "next/server";
import { timingSafeEqual } from "crypto";
import { serverEnv } from "@/config";
import { setSessionCookies, type TokenPair } from "@/lib/auth/cookies";
import { OAUTH_STATE_COOKIE } from "@/lib/auth/oauth";

interface GoogleTokenResponse {
  user: unknown;
  tokens: TokenPair;
}

/** Constant-time compare that tolerates differing lengths without throwing. */
function safeEqual(a: string, b: string): boolean {
  const ab = Buffer.from(a);
  const bb = Buffer.from(b);
  if (ab.length !== bb.length) return false;
  return timingSafeEqual(ab, bb);
}

function fail(req: Request, reason: string): NextResponse {
  const res = NextResponse.redirect(new URL(`/login?error=${reason}`, req.url));
  res.cookies.delete(OAUTH_STATE_COOKIE);
  return res;
}

export async function GET(req: Request): Promise<NextResponse> {
  const url = new URL(req.url);
  const code = url.searchParams.get("code");
  const state = url.searchParams.get("state");
  if (url.searchParams.get("error")) return fail(req, "oauth_denied");
  if (!code || !state) return fail(req, "oauth_invalid");

  // Validate CSRF state and recover the optional post-login destination.
  const cookie = req.headers
    .get("cookie")
    ?.split(";")
    .map((c) => c.trim())
    .find((c) => c.startsWith(`${OAUTH_STATE_COOKIE}=`));
  const cookieValue = cookie
    ? decodeURIComponent(cookie.slice(OAUTH_STATE_COOKIE.length + 1))
    : "";
  const [expectedState, nextParam = ""] = cookieValue.split("|");

  if (!expectedState || !safeEqual(expectedState, state)) {
    return fail(req, "oauth_state");
  }

  let data: GoogleTokenResponse;
  try {
    const res = await fetch(`${serverEnv().apiV1Url}/auth/google/token`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
      cache: "no-store",
    });
    if (!res.ok) return fail(req, "oauth_exchange");
    data = (await res.json()) as GoogleTokenResponse;
  } catch {
    return fail(req, "oauth_exchange");
  }

  // Only allow same-origin relative redirects for `next`.
  const dest = nextParam && nextParam.startsWith("/") ? nextParam : "/dashboard";
  const res = NextResponse.redirect(new URL(dest, req.url));
  setSessionCookies(res, data.tokens);
  res.cookies.delete(OAUTH_STATE_COOKIE);
  return res;
}
