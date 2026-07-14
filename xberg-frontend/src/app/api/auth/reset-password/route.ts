import { makePassthrough } from "@/lib/api/bff-passthrough";

export const POST = makePassthrough("/auth/reset-password", "Password reset failed.");
