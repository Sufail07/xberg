import { makePassthrough } from "@/lib/api/bff-passthrough";

export const POST = makePassthrough("/auth/verify-email", "Verification failed.");
