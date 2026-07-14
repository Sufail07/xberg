/**
 * BFF: explicit refresh. Rarely called directly (the proxy refreshes on 401),
 * but exposed so the client can proactively rotate. Uses the single-flight
 * refresh and writes rotated cookies; clears them if refresh fails.
 */
import { NextResponse } from "next/server";
import { refreshSession } from "@/lib/api/bff";
import { setSessionCookies, clearSessionCookies } from "@/lib/auth/cookies";

export async function POST(): Promise<NextResponse> {
  const rotated = await refreshSession();
  if (!rotated) {
    const res = NextResponse.json(
      { error: { code: "unauthenticated", message: "Session expired." } },
      { status: 401 },
    );
    clearSessionCookies(res);
    return res;
  }
  const res = NextResponse.json({ ok: true });
  setSessionCookies(res, rotated);
  return res;
}
