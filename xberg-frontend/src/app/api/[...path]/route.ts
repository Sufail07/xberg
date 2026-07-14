/**
 * BFF catch-all. Every same-origin `/api/*` call that isn't an explicit auth
 * route lands here and is proxied to FastAPI with the access-token cookie,
 * refreshing once on 401. This is the data path for all feature modules
 * (trades, analytics, journal, …) — the browser never holds a token.
 *
 * `/api/auth/*` routes are matched by their own handlers and never reach here.
 */
import type { NextResponse } from "next/server";
import { proxyApi } from "@/lib/api/bff";

async function handler(
  req: Request,
  ctx: { params: Promise<{ path: string[] }> },
): Promise<NextResponse> {
  const { path } = await ctx.params;
  return proxyApi(req, `/${path.join("/")}`);
}

export {
  handler as GET,
  handler as POST,
  handler as PUT,
  handler as PATCH,
  handler as DELETE,
};
