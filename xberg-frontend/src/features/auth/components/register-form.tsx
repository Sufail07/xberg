"use client";

import { useRouter } from "next/navigation";
import type { Route } from "next";
import Link from "next/link";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api/errors";
import { useRegister } from "../hooks";
import { registerSchema, type RegisterInput } from "../types";
import { useAuthFlow } from "../store";
import { FormField } from "./form-field";
import { GoogleButton } from "./google-button";
import { AuthError } from "./auth-error";

export function RegisterForm() {
  const router = useRouter();
  const registerMut = useRegister();
  const setPending = useAuthFlow((s) => s.setPending);

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<RegisterInput>({ resolver: zodResolver(registerSchema) });

  async function onSubmit(values: RegisterInput) {
    try {
      const result = await registerMut.mutateAsync(values);
      // Registration doesn't sign you in — carry email + dev token to verify.
      setPending(values.email, result.verification_token);
      router.push("/verify-email" as Route);
    } catch (err) {
      if (err instanceof ApiError && err.fieldErrors) {
        for (const [field, message] of Object.entries(err.fieldErrors)) {
          setError(field as keyof RegisterInput, { message });
        }
      }
    }
  }

  const topError =
    registerMut.error instanceof ApiError && !registerMut.error.fieldErrors
      ? registerMut.error.message
      : undefined;

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
      <AuthError message={topError} />

      <FormField
        label="Full name"
        autoComplete="name"
        placeholder="Jane Trader"
        hint="Optional"
        error={errors.full_name?.message}
        {...register("full_name")}
      />
      <FormField
        label="Email"
        type="email"
        autoComplete="email"
        placeholder="you@example.com"
        error={errors.email?.message}
        {...register("email")}
      />
      <FormField
        label="Password"
        type="password"
        autoComplete="new-password"
        placeholder="At least 8 characters"
        error={errors.password?.message}
        {...register("password")}
      />

      <Button type="submit" className="w-full" disabled={isSubmitting}>
        {isSubmitting ? "Creating account…" : "Create account"}
      </Button>

      <GoogleButton />

      <p className="text-center text-sm text-muted-foreground">
        Already have an account?{" "}
        <Link href="/login" className="text-foreground hover:underline">
          Sign in
        </Link>
      </p>
    </form>
  );
}
