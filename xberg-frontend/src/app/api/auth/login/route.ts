/**
 * BFF: email/password login. Proxies FastAPI `/auth/login`, then moves the
 * returned tokens into httpOnly cookies. The browser only ever receives the
 * user object — never the tokens.
 */
import { NextResponse } from "next/server";
import { serverFetch } from "@/lib/api/server";
import { readJson, errorResponse } from "@/lib/api/bff";
import { setSessionCookies, type TokenPair } from "@/lib/auth/cookies";

interface BackendUser {
  id: string;
  email: string;
  full_name: string | null;
  plan_tier: string;
  is_verified: boolean;
  roles: string[];
}
interface LoginBackendResponse {
  user: BackendUser;
  tokens: TokenPair;
}

export async function POST(req: Request): Promise<NextResponse> {
  const body = await readJson(req);
  try {
    const data = await serverFetch<LoginBackendResponse>({
      path: "/auth/login",
      method: "POST",
      body,
      auth: false, // logging in — no existing token
    });
    const res = NextResponse.json({ user: data.user });
    setSessionCookies(res, data.tokens);
    return res;
  } catch (err) {
    return errorResponse(err, "Login failed.");
  }
}
