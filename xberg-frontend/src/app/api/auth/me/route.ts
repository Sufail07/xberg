/**
 * BFF: current user. GET /api/auth/me proxies FastAPI `/auth/me` (with the
 * access-token cookie), refreshing once on 401 via the shared proxy. Returns
 * `{ user }`; a 401 that survives refresh clears the cookies.
 */
import { NextResponse } from "next/server";
import { proxyApi } from "@/lib/api/bff";

export async function GET(req: Request): Promise<NextResponse> {
  const res = await proxyApi(req, "/auth/me");
  if (!res.ok) return res;

  // FastAPI /me returns the bare UserResponse; wrap as { user } for the client.
  const user = await res.json().catch(() => null);
  const wrapped = NextResponse.json({ user }, { status: 200 });
  // Preserve any rotated Set-Cookie headers from the proxy.
  res.cookies.getAll().forEach((c) => wrapped.cookies.set(c));
  return wrapped;
}
