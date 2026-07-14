"use client";

import { Check, Plus } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/shared/empty-state";
import { useTags } from "../hooks";
import type { Tag } from "../types";

/**
 * Toggle-chip tag picker sourced from the user's tag library. Selection is a
 * set of tag ids; the parent persists via setTradeTags.
 */
export function TagPicker({
  selected,
  onToggle,
}: {
  selected: Set<string>;
  onToggle: (tagId: string) => void;
}) {
  const tags = useTags();

  if (tags.isLoading) {
    return <div className="h-8 animate-pulse rounded-md bg-muted" />;
  }

  const library = tags.data ?? [];
  if (library.length === 0) {
    return (
      <p className="text-xs text-muted-foreground">
        No tags yet. Create tags on the{" "}
        <span className="font-medium text-foreground">Journal</span> page, then attach them here.
      </p>
    );
  }

  return (
    <div className="flex flex-wrap gap-1.5">
      {library.map((tag: Tag) => {
        const on = selected.has(tag.id);
        return (
          <button
            key={tag.id}
            type="button"
            onClick={() => onToggle(tag.id)}
            className={cn(
              "inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs transition-colors",
              on
                ? "border-transparent bg-secondary text-secondary-foreground"
                : "border-border text-muted-foreground hover:text-foreground",
            )}
          >
            <span
              className="h-2 w-2 rounded-full"
              style={{ backgroundColor: tag.color }}
            />
            {tag.name}
            {on && <Check className="h-3 w-3" />}
          </button>
        );
      })}
    </div>
  );
}

/** Compact read-only tag list (used elsewhere if needed). */
export function TagList({ tags }: { tags: Tag[] }) {
  if (tags.length === 0) return null;
  return (
    <div className="flex flex-wrap gap-1.5">
      {tags.map((t) => (
        <span
          key={t.id}
          className="inline-flex items-center gap-1 rounded-full border border-border px-2 py-0.5 text-xs"
        >
          <span className="h-2 w-2 rounded-full" style={{ backgroundColor: t.color }} />
          {t.name}
        </span>
      ))}
    </div>
  );
}

export function EmptyTagLibrary({ onCreate }: { onCreate: () => void }) {
  return (
    <EmptyState
      title="No tags yet"
      description="Tags let you group trades by setup, session, or mistake — then filter and analyse by them."
      action={
        <Button onClick={onCreate}>
          <Plus className="h-4 w-4" />
          Create tag
        </Button>
      }
    />
  );
}
