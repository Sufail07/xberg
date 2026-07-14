/**
 * Auth DTOs + Zod schemas — mirror the backend Pydantic contracts exactly
 * (see backend `modules/auth/presentation/v1/schemas.py`). Forms validate with
 * these; API responses are typed from them. Do not add fields the backend
 * doesn't send.
 */
import { z } from "zod";

/** UserResponse — the identity projection returned by /me and login. */
export const userSchema = z.object({
  id: z.string().uuid(),
  email: z.string().email(),
  full_name: z.string().nullable(),
  plan_tier: z.string(),
  is_verified: z.boolean(),
  roles: z.array(z.string()),
});
export type User = z.infer<typeof userSchema>;

// --- Form schemas (client-side validation) ---------------------------------

export const loginSchema = z.object({
  email: z.string().min(1, "Email is required").email("Enter a valid email"),
  password: z.string().min(1, "Password is required"),
});
export type LoginInput = z.infer<typeof loginSchema>;

export const registerSchema = z.object({
  full_name: z
    .string()
    .max(255, "Name is too long")
    .optional()
    .or(z.literal("")),
  email: z.string().min(1, "Email is required").email("Enter a valid email"),
  password: z
    .string()
    .min(8, "At least 8 characters")
    .max(128, "Password is too long"),
});
export type RegisterInput = z.infer<typeof registerSchema>;

export const forgotPasswordSchema = z.object({
  email: z.string().min(1, "Email is required").email("Enter a valid email"),
});
export type ForgotPasswordInput = z.infer<typeof forgotPasswordSchema>;

export const resetPasswordSchema = z
  .object({
    token: z.string().min(1, "Reset token is required"),
    new_password: z
      .string()
      .min(8, "At least 8 characters")
      .max(128, "Password is too long"),
    confirm_password: z.string().min(1, "Confirm your password"),
  })
  .refine((v) => v.new_password === v.confirm_password, {
    message: "Passwords don't match",
    path: ["confirm_password"],
  });
export type ResetPasswordInput = z.infer<typeof resetPasswordSchema>;

export const verifyEmailSchema = z.object({
  token: z.string().min(1, "Verification token is required"),
});
export type VerifyEmailInput = z.infer<typeof verifyEmailSchema>;

// --- Response shapes (from the BFF, tokens stripped into cookies) ----------

/** BFF login/me response: just the user (tokens live in httpOnly cookies). */
export interface SessionResponse {
  user: User;
}

/** BFF register response: 201, no session; dev token echoed in local only. */
export interface RegisterResponse {
  user: User;
  verification_token?: string | null;
}

/** message + optional dev-only token (forgot/resend), passed through by BFF. */
export interface MessageResponse {
  message: string;
  debug_token?: string | null;
}
