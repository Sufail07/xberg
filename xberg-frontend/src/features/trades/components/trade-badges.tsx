import { cn } from "@/lib/utils";
import { Badge } from "@/components/ui/badge";
import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import type { TradeDirection, TradeStatus } from "../types";

export function DirectionBadge({ direction }: { direction: TradeDirection }) {
  const long = direction === "long";
  const Icon = long ? ArrowUpRight : ArrowDownRight;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 text-xs font-medium capitalize",
        long ? "text-profit" : "text-loss",
      )}
    >
      <Icon className="h-3.5 w-3.5" />
      {direction}
    </span>
  );
}

const STATUS_VARIANT: Record<
  TradeStatus,
  "default" | "outline" | "profit" | "loss"
> = {
  open: "default",
  closed: "outline",
  cancelled: "outline",
};

export function TradeStatusBadge({ status }: { status: TradeStatus }) {
  return (
    <Badge variant={STATUS_VARIANT[status]} className="capitalize">
      {status}
    </Badge>
  );
}
