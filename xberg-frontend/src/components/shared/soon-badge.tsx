import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

/** Small uppercase hairline chip marking gated/unreleased modules. */
export function SoonBadge({ className }: { className?: string }) {
  return (
    <Badge variant="marker" className={cn("shrink-0", className)}>
      Soon
    </Badge>
  );
}
