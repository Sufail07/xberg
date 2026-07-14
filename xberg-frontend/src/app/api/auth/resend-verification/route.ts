import { makePassthrough } from "@/lib/api/bff-passthrough";

export const POST = makePassthrough(
  "/auth/resend-verification",
  "Could not resend verification.",
);
