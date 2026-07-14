"use client";

import { useState } from "react";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@/components/ui/button";
import { env } from "@/config";
import { ApiError } from "@/lib/api/errors";
import { useForgotPassword } from "../hooks";
import { forgotPasswordSchema, type ForgotPasswordInput } from "../types";
import { FormField } from "./form-field";
import { AuthError } from "./auth-error";
import { DevTokenHint } from "./dev-token-hint";

export function ForgotPasswordForm() {
  const forgot = useForgotPassword();
  const [sent, setSent] = useState(false);
  const [devToken, setDevToken] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ForgotPasswordInput>({ resolver: zodResolver(forgotPasswordSchema) });

  async function onSubmit(values: ForgotPasswordInput) {
    const res = await forgot.mutateAsync(values);
    setDevToken(res.debug_token ?? null);
    setSent(true);
  }

  if (sent) {
    return (
      <div className="space-y-4">
        <p className="text-sm text-muted-foreground">
          If an account exists for that email, we&apos;ve sent a reset link.
        </p>
        {env.environment === "local" && devToken && (
          <DevTokenHint
            label="Dev: reset token"
            token={devToken}
            actionLabel="Open reset form"
            onAction={() => {
              window.location.href = `/reset-password?token=${encodeURIComponent(devToken)}`;
            }}
          />
        )}
        <Button asChild variant="outline" className="w-full">
          <Link href="/login">Back to sign in</Link>
        </Button>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
      {forgot.error instanceof ApiError && (
        <AuthError message={forgot.error.message} />
      )}
      <FormField
        label="Email"
        type="email"
        autoComplete="email"
        placeholder="you@example.com"
        error={errors.email?.message}
        {...register("email")}
      />
      <Button type="submit" className="w-full" disabled={isSubmitting}>
        {isSubmitting ? "Sending…" : "Send reset link"}
      </Button>
      <p className="text-center text-sm text-muted-foreground">
        <Link href="/login" className="text-foreground hover:underline">
          Back to sign in
        </Link>
      </p>
    </form>
  );
}
