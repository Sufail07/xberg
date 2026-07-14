"use client";

import { useRouter, useSearchParams } from "next/navigation";
import type { Route } from "next";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api/errors";
import { useLogin } from "../hooks";
import { loginSchema, type LoginInput } from "../types";
import { FormField } from "./form-field";
import { GoogleButton } from "./google-button";
import { AuthError } from "./auth-error";

/** Only same-origin relative paths are allowed as a post-login destination. */
function safeNext(next: string | null): string {
  return next && next.startsWith("/") && !next.startsWith("//") ? next : "/dashboard";
}

const OAUTH_ERRORS: Record<string, string> = {
  oauth_state: "Google sign-in expired or was tampered with. Please try again.",
  oauth_exchange: "We couldn't complete Google sign-in. Please try again.",
  oauth_denied: "Google sign-in was cancelled.",
  oauth_invalid: "Google sign-in returned an invalid response.",
  oauth_unavailable: "Google sign-in is unavailable right now.",
};

export function LoginForm() {
  const router = useRouter();
  const params = useSearchParams();
  const next = safeNext(params.get("next"));
  const oauthError = params.get("error");
  const login = useLogin();

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<LoginInput>({ resolver: zodResolver(loginSchema) });

  async function onSubmit(values: LoginInput) {
    try {
      await login.mutateAsync(values);
      router.replace(next as Route);
      router.refresh();
    } catch (err) {
      if (err instanceof ApiError && err.fieldErrors) {
        for (const [field, message] of Object.entries(err.fieldErrors)) {
          setError(field as keyof LoginInput, { message });
        }
      }
      // Non-field errors render via <AuthError> below.
    }
  }

  const topError =
    login.error instanceof ApiError && !login.error.fieldErrors
      ? login.error.message
      : oauthError
        ? (OAUTH_ERRORS[oauthError] ?? "Sign-in failed. Please try again.")
        : undefined;

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
      <AuthError message={topError} />

      <FormField
        label="Email"
        type="email"
        autoComplete="email"
        placeholder="you@example.com"
        error={errors.email?.message}
        {...register("email")}
      />
      <div className="space-y-1.5">
        <FormField
          label="Password"
          type="password"
          autoComplete="current-password"
          placeholder="••••••••"
          error={errors.password?.message}
          {...register("password")}
        />
        <div className="flex justify-end">
          <Link
            href="/forgot-password"
            className="text-xs text-muted-foreground hover:text-foreground"
          >
            Forgot password?
          </Link>
        </div>
      </div>

      <Button type="submit" className="w-full" disabled={isSubmitting}>
        {isSubmitting ? "Signing in…" : "Sign in"}
      </Button>

      <Divider />
      <GoogleButton next={next} />

      <p className="text-center text-sm text-muted-foreground">
        Don&apos;t have an account?{" "}
        <Link href="/register" className="text-foreground hover:underline">
          Create one
        </Link>
      </p>
    </form>
  );
}

function Divider() {
  return (
    <div className="relative py-1">
      <div className="absolute inset-0 flex items-center">
        <span className="w-full border-t border-border" />
      </div>
      <div className="relative flex justify-center">
        <span className="bg-card px-2 text-xs text-muted-foreground">or</span>
      </div>
    </div>
  );
}
