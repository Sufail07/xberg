import type { ReactNode } from "react";
import Link from "next/link";

/** Minimal centered frame for auth screens. Real forms land in Slice 2. */
export default function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center px-4">
      <Link href="/" className="mb-8 flex items-center gap-2">
        <span className="flex h-8 w-8 items-center justify-center rounded-md bg-foreground text-background">
          <span className="text-sm font-bold">X</span>
        </span>
        <span className="text-base font-semibold tracking-tight">Xberg</span>
      </Link>
      <div className="w-full max-w-sm">{children}</div>
    </div>
  );
}
