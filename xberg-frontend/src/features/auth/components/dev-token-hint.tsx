/**
 * Dev-only affordance: shows a backend-echoed token (verification / reset) with
 * a one-click action to use it. Rendered ONLY when env is local — callers gate
 * on `env.environment === "local"`. Never appears in production.
 */
"use client";

import { Button } from "@/components/ui/button";

interface DevTokenHintProps {
  label: string;
  token: string;
  actionLabel: string;
  onAction: () => void;
}

export function DevTokenHint({
  label,
  token,
  actionLabel,
  onAction,
}: DevTokenHintProps) {
  return (
    <div className="space-y-2 rounded-md border border-dashed border-border bg-muted/40 p-3">
      <p className="text-[11px] font-medium uppercase tracking-wide text-muted-foreground">
        {label}
      </p>
      <code className="block truncate rounded bg-background px-2 py-1 text-xs text-foreground">
        {token}
      </code>
      <Button
        type="button"
        size="sm"
        variant="secondary"
        className="w-full"
        onClick={onAction}
      >
        {actionLabel}
      </Button>
    </div>
  );
}
