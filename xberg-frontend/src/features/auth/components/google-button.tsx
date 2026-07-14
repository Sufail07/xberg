/**
 * "Continue with Google" — a plain link (not fetch) to the BFF start route so
 * the browser follows the OAuth redirect chain. Carries an optional `next`.
 */
"use client";

import { Button } from "@/components/ui/button";

export function GoogleButton({ next }: { next?: string }) {
  const href = next
    ? `/api/auth/google?next=${encodeURIComponent(next)}`
    : "/api/auth/google";

  return (
    <Button asChild variant="outline" className="w-full">
      <a href={href}>
        <GoogleGlyph />
        Continue with Google
      </a>
    </Button>
  );
}

function GoogleGlyph() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden className="size-4">
      <path
        fill="#EA4335"
        d="M12 10.2v3.9h5.5c-.24 1.4-1.7 4.1-5.5 4.1-3.3 0-6-2.7-6-6.1s2.7-6.1 6-6.1c1.9 0 3.1.8 3.9 1.5l2.6-2.5C16.9 3.1 14.7 2 12 2 6.9 2 2.8 6.1 2.8 12S6.9 22 12 22c6.9 0 9.2-4.8 9.2-7.3 0-.5-.05-.8-.1-1.2H12z"
      />
    </svg>
  );
}
