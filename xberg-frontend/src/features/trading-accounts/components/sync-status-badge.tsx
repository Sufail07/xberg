import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import type { SyncStatus } from "../types";

const STATUS_META: Record<
  SyncStatus,
  { label: string; dot: string; variant: "default" | "outline" | "profit" | "loss" }
> = {
  active: { label: "Active", dot: "bg-profit", variant: "profit" },
  syncing: { label: "Syncing", dot: "bg-primary", variant: "default" },
  pending: { label: "Pending", dot: "bg-muted-foreground", variant: "outline" },
  disabled: { label: "Disabled", dot: "bg-muted-foreground", variant: "outline" },
  error: { label: "Error", dot: "bg-loss", variant: "loss" },
};

export function SyncStatusBadge({ status }: { status: SyncStatus }) {
  const meta = STATUS_META[status];
  return (
    <Badge variant={meta.variant} className="gap-1.5">
      <span className={cn("h-1.5 w-1.5 rounded-full", meta.dot)} />
      {meta.label}
    </Badge>
  );
}
