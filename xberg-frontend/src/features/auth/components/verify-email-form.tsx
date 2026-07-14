"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Button } from "@/components/ui/button";
import { env } from "@/config";
import { ApiError } from "@/lib/api/errors";
import { useVerifyEmail, useResendVerification } from "../hooks";
import { useAuthFlow } from "../store";
import { AuthError } from "./auth-error";
import { DevTokenHint } from "./dev-token-hint";

type Status = "idle" | "verifying" | "success" | "error";

export function VerifyEmailForm() {
  const params = useSearchParams();
  const urlToken = params.get("token");
  const verify = useVerifyEmail();
  const resend = useResendVerification();
  const { pendingEmail, devVerificationToken, clear } = useAuthFlow();

  const [status, setStatus] = useState<Status>(urlToken ? "verifying" : "idle");
  const [message, setMessage] = useState<string>();
  const attempted = useRef(false);

  // Auto-verify when a token arrives via the emailed link.
  useEffect(() => {
    if (!urlToken || attempted.current) return;
    attempted.current = true;
    verify
      .mutateAsync({ token: urlToken })
      .then(() => {
        setStatus("success");
        clear();
      })
      .catch((err) => {
        setStatus("error");
        setMessage(
          err instanceof ApiError ? err.message : "Verification failed.",
        );
      });
  }, [urlToken, verify, clear]);

  if (status === "success") {
    return (
      <div className="space-y-4 text-center">
        <p className="text-sm text-muted-foreground">
          Your email is verified. You can sign in now.
        </p>
        <Button asChild className="w-full">
          <Link href="/login">Continue to sign in</Link>
        </Button>
      </div>
    );
  }

  if (status === "verifying") {
    return (
      <p className="text-center text-sm text-muted-foreground">
        Verifying your email…
      </p>
    );
  }

  // "Check your email" state (post-register, or a failed/expired link).
  async function onDevVerify(token: string) {
    try {
      await verify.mutateAsync({ token });
      setStatus("success");
      clear();
    } catch (err) {
      setStatus("error");
      setMessage(err instanceof ApiError ? err.message : "Verification failed.");
    }
  }

  const canResend = Boolean(pendingEmail);

  return (
    <div className="space-y-4">
      {status === "error" && <AuthError message={message} />}

      <p className="text-sm text-muted-foreground">
        {pendingEmail ? (
          <>
            We sent a verification link to{" "}
            <span className="font-medium text-foreground">{pendingEmail}</span>.
            Open it to activate your account.
          </>
        ) : (
          <>Check your inbox for a verification link to activate your account.</>
        )}
      </p>

      {env.environment === "local" && devVerificationToken && (
        <DevTokenHint
          label="Dev: verification token"
          token={devVerificationToken}
          actionLabel="Verify now"
          onAction={() => onDevVerify(devVerificationToken)}
        />
      )}

      {canResend && (
        <Button
          type="button"
          variant="outline"
          className="w-full"
          disabled={resend.isPending}
          onClick={() => resend.mutate(pendingEmail!)}
        >
          {resend.isPending
            ? "Resending…"
            : resend.isSuccess
              ? "Verification email resent"
              : "Resend verification email"}
        </Button>
      )}

      <p className="text-center text-sm text-muted-foreground">
        <Link href="/login" className="text-foreground hover:underline">
          Back to sign in
        </Link>
      </p>
    </div>
  );
}
