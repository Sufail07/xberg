/**
 * BFF: start Google OAuth. Generates a CSRF `state`, stores it in a same-origin
 * httpOnly cookie, fetches the provider consent URL from the backend
 * (`/auth/google/authorize-url`), and 302-redirects the browser to Google.
 *
 * The frontend owns the state cookie (not the backend) so the whole flow stays
 * same-origin and the eventual tokens can be set as httpOnly cookies here.
 */
import { NextResponse } from "next/server";
import { randomBytes } from "crypto";
import { serverEnv } from "@/config";
import { OAUTH_STATE_COOKIE } from "@/lib/auth/oauth";

export async function GET(req: Request): Promise<NextResponse> {
  const state = randomBytes(24).toString("base64url");

  // Preserve an optional post-login destination across the round-trip.
  const nextParam = new URL(req.url).searchParams.get("next") ?? "";

  let consentUrl: string;
  try {
    const res = await fetch(
      `${serverEnv().apiV1Url}/auth/google/authorize-url?state=${encodeURIComponent(state)}`,
      { cache: "no-store" },
    );
    if (!res.ok) {
      return NextResponse.redirect(new URL("/login?error=oauth_unavailable", req.url));
    }
    const data = (await res.json()) as { url: string };
    consentUrl = data.url;
  } catch {
    return NextResponse.redirect(new URL("/login?error=oauth_unavailable", req.url));
  }

  const res = NextResponse.redirect(consentUrl);
  const isProd = process.env.NODE_ENV === "production";
  res.cookies.set(OAUTH_STATE_COOKIE, `${state}|${nextParam}`, {
    httpOnly: true,
    secure: isProd,
    sameSite: "lax",
    path: "/",
    maxAge: 600, // 10 minutes to complete the round-trip
  });
  return res;
}
