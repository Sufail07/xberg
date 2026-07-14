/**
 * BFF: registration. Proxies FastAPI `/auth/register`. Registration does NOT
 * create a session (the user must verify their email, then log in), so no
 * cookies are set here. The dev-only `verification_token` is passed through
 * ONLY in non-production to ease local testing.
 */
import { NextResponse } from "next/server";
import { serverFetch } from "@/lib/api/server";
import { readJson, errorResponse } from "@/lib/api/bff";

interface RegisterBackendResponse {
  user: unknown;
  verification_token?: string | null;
}

const isProd = process.env.NODE_ENV === "production";

export async function POST(req: Request): Promise<NextResponse> {
  const body = await readJson(req);
  try {
    const data = await serverFetch<RegisterBackendResponse>({
      path: "/auth/register",
      method: "POST",
      body,
      auth: false,
    });
    return NextResponse.json(
      {
        user: data.user,
        // Never leak the dev token in production, even if the backend sends it.
        verification_token: isProd ? undefined : data.verification_token,
      },
      { status: 201 },
    );
  } catch (err) {
    return errorResponse(err, "Registration failed.");
  }
}
