import { Suspense } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { RegisterForm } from "@/features/auth/components";

export const metadata = { title: "Create account" };

export default function RegisterPage() {
  return (
    <Card>
      <CardHeader className="space-y-1">
        <CardTitle className="text-xl">Create your account</CardTitle>
        <CardDescription>Start journaling and analysing your trades.</CardDescription>
      </CardHeader>
      <CardContent>
        <Suspense fallback={<div className="h-72 animate-pulse rounded-md bg-muted/40" />}>
          <RegisterForm />
        </Suspense>
      </CardContent>
    </Card>
  );
}
