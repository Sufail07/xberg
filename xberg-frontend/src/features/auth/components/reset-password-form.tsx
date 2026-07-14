"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api/errors";
import { useResetPassword } from "../hooks";
import { resetPasswordSchema, type ResetPasswordInput } from "../types";
import { FormField } from "./form-field";
import { AuthError } from "./auth-error";

export function ResetPasswordForm() {
  const router = useRouter();
  const params = useSearchParams();
  const reset = useResetPassword();
  const [done, setDone] = useState(false);

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<ResetPasswordInput>({
    resolver: zodResolver(resetPasswordSchema),
    defaultValues: { token: params.get("token") ?? "" },
  });

  async function onSubmit(values: ResetPasswordInput) {
    try {
      await reset.mutateAsync(values);
      setDone(true);
      setTimeout(() => router.replace("/login"), 1500);
    } catch (err) {
      if (err instanceof ApiError && err.fieldErrors) {
        for (const [field, message] of Object.entries(err.fieldErrors)) {
          setError(field as keyof ResetPasswordInput, { message });
        }
      }
    }
  }

  if (done) {
    return (
      <div className="space-y-4 text-center">
        <p className="text-sm text-muted-foreground">
          Password updated. Redirecting you to sign in…
        </p>
        <Button asChild className="w-full">
          <Link href="/login">Sign in now</Link>
        </Button>
      </div>
    );
  }

  const topError =
    reset.error instanceof ApiError && !reset.error.fieldErrors
      ? reset.error.message
      : undefined;

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
      <AuthError message={topError} />

      {/* Token normally arrives via ?token= (kept in a hidden field). If it's
          missing, expose an input so the user can paste it manually. */}
      {params.get("token") ? (
        <input type="hidden" {...register("token")} />
      ) : (
        <FormField
          label="Reset token"
          placeholder="Paste the token from your email"
          error={errors.token?.message}
          {...register("token")}
        />
      )}

      <FormField
        label="New password"
        type="password"
        autoComplete="new-password"
        placeholder="At least 8 characters"
        error={errors.new_password?.message}
        {...register("new_password")}
      />
      <FormField
        label="Confirm password"
        type="password"
        autoComplete="new-password"
        placeholder="Re-enter your password"
        error={errors.confirm_password?.message}
        {...register("confirm_password")}
      />

      <Button type="submit" className="w-full" disabled={isSubmitting}>
        {isSubmitting ? "Updating…" : "Update password"}
      </Button>
      <p className="text-center text-sm text-muted-foreground">
        <Link href="/login" className="text-foreground hover:underline">
          Back to sign in
        </Link>
      </p>
    </form>
  );
}
