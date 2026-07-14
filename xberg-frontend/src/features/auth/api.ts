/**
 * Auth API — browser-side calls to the same-origin BFF (`/api/auth/*`).
 * These never touch FastAPI directly; the route handlers proxy and manage the
 * httpOnly session cookies. Responses are validated against the mirror schemas.
 */
"use client";

import { http } from "@/lib/api/client";
import {
  userSchema,
  type ForgotPasswordInput,
  type LoginInput,
  type MessageResponse,
  type RegisterInput,
  type RegisterResponse,
  type ResetPasswordInput,
  type SessionResponse,
  type User,
  type VerifyEmailInput,
} from "./types";

export const authApi = {
  /** POST /api/auth/login → sets cookies, returns the user. */
  async login(input: LoginInput): Promise<User> {
    const data = await http.post<SessionResponse>("/auth/login", input);
    return userSchema.parse(data.user);
  },

  /** POST /api/auth/register → 201, no session (verification required). */
  register(input: RegisterInput): Promise<RegisterResponse> {
    const body = {
      email: input.email,
      password: input.password,
      full_name: input.full_name ? input.full_name : null,
    };
    return http.post<RegisterResponse>("/auth/register", body);
  },

  /** POST /api/auth/verify-email → marks the account verified. */
  verifyEmail(input: VerifyEmailInput): Promise<MessageResponse> {
    return http.post<MessageResponse>("/auth/verify-email", input);
  },

  /** POST /api/auth/resend-verification → re-sends the link (dev token echoed). */
  resendVerification(email: string): Promise<MessageResponse> {
    return http.post<MessageResponse>("/auth/resend-verification", { email });
  },

  /** POST /api/auth/forgot-password → always 200 (avoids account enumeration). */
  forgotPassword(input: ForgotPasswordInput): Promise<MessageResponse> {
    return http.post<MessageResponse>("/auth/forgot-password", input);
  },

  /** POST /api/auth/reset-password → sets a new password from a token. */
  resetPassword(input: ResetPasswordInput): Promise<MessageResponse> {
    return http.post<MessageResponse>("/auth/reset-password", {
      token: input.token,
      new_password: input.new_password,
    });
  },

  /** GET /api/auth/me → current user, or throws 401 if unauthenticated. */
  async me(): Promise<User> {
    const data = await http.get<SessionResponse>("/auth/me");
    return userSchema.parse(data.user);
  },

  /** POST /api/auth/logout → revokes the session and clears cookies. */
  logout(): Promise<MessageResponse> {
    return http.post<MessageResponse>("/auth/logout");
  },
};
