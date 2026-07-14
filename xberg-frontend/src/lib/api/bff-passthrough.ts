/**
 * Passthrough BFF handlers for unauthenticated auth actions that neither read
 * nor set a session (verify-email, resend-verification, forgot/reset password).
 *
 * They forward the JSON body to FastAPI and return its response verbatim. The
 * backend's dev-only `debug_token`/`verification_token` fields are stripped in
 * production so they can never leak.
 */
import { NextResponse } from "next/server";
import { serverFetch } from "@/lib/api/server";
import { readJson, errorResponse } from "@/lib/api/bff";

const isProd = process.env.NODE_ENV === "production";
const DEV_ONLY_FIELDS = ["debug_token", "verification_token"] as const;

export function makePassthrough(backendPath: string, fallbackMessage: string) {
  return async function POST(req: Request): Promise<NextResponse> {
    const body = await readJson(req);
    try {
      const data = await serverFetch<Record<string, unknown>>({
        path: backendPath,
        method: "POST",
        body,
        auth: false,
      });
      if (isProd && data && typeof data === "object") {
        for (const field of DEV_ONLY_FIELDS) delete data[field];
      }
      return NextResponse.json(data);
    } catch (err) {
      return errorResponse(err, fallbackMessage);
    }
  };
}
