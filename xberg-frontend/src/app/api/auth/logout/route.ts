/**
 * BFF: logout. Revokes the refresh token server-side, then clears both session
 * cookies regardless of the backend outcome (the client is signing out either
 * way). Reads the refresh token from the httpOnly cookie — the browser never
 * has to supply it.
 */
import { NextResponse } from "next/server";
import { cookies } from "next/headers";
import { serverEnv } from "@/config";
import { REFRESH_COOKIE, clearSessionCookies } from "@/lib/auth/cookies";

export async function POST(): Promise<NextResponse> {
  const store = await cookies();
  const refreshToken = store.get(REFRESH_COOKIE)?.value;

  if (refreshToken) {
    try {
      await fetch(`${serverEnv().apiV1Url}/auth/logout`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: refreshToken }),
        cache: "no-store",
      });
    } catch {
      // Best-effort: proceed to clear cookies even if revocation failed.
    }
  }

  const res = NextResponse.json({ message: "Logged out." });
  clearSessionCookies(res);
  return res;
}
