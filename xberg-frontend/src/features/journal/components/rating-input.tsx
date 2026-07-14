"use client";

import { Star } from "lucide-react";
import { cn } from "@/lib/utils";

/** 1–5 star rating. Click a star to set; click the active star to clear. */
export function RatingInput({
  value,
  onChange,
}: {
  value: number | null;
  onChange: (v: number | null) => void;
}) {
  return (
    <div className="flex items-center gap-1">
      {[1, 2, 3, 4, 5].map((n) => {
        const active = value != null && n <= value;
        return (
          <button
            key={n}
            type="button"
            aria-label={`${n} star${n > 1 ? "s" : ""}`}
            onClick={() => onChange(value === n ? null : n)}
            className="rounded p-0.5 text-muted-foreground transition-colors hover:text-foreground"
          >
            <Star
              className={cn("h-5 w-5", active && "fill-foreground text-foreground")}
            />
          </button>
        );
      })}
      {value != null && (
        <button
          type="button"
          onClick={() => onChange(null)}
          className="ml-1 text-xs text-muted-foreground hover:text-foreground"
        >
          Clear
        </button>
      )}
    </div>
  );
}
