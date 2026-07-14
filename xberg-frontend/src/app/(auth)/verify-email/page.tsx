import { Suspense } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { VerifyEmailForm } from "@/features/auth/components";

export const metadata = { title: "Verify your email" };

export default function VerifyEmailPage() {
  return (
    <Card>
      <CardHeader className="space-y-1">
        <CardTitle className="text-xl">Verify your email</CardTitle>
        <CardDescription>One more step to activate your account.</CardDescription>
      </CardHeader>
      <CardContent>
        <Suspense fallback={<div className="h-40 animate-pulse rounded-md bg-muted/40" />}>
          <VerifyEmailForm />
        </Suspense>
      </CardContent>
    </Card>
  );
}
