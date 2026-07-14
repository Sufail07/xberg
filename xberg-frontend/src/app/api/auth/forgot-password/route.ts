import { makePassthrough } from "@/lib/api/bff-passthrough";

export const POST = makePassthrough(
  "/auth/forgot-password",
  "Could not process request.",
);
