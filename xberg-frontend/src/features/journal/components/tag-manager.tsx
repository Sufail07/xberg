"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { Plus, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { FormField } from "@/features/auth/components/form-field";
import { Label } from "@/components/ui/label";
import { AuthError } from "@/features/auth/components/auth-error";
import { QueryBoundary } from "@/components/shared/query-boundary";
import { PageHeader } from "@/components/shared/page-header";
import { ApiError } from "@/lib/api/errors";
import { useCreateTag, useDeleteTag, useTags } from "../hooks";
import { createTagSchema, type CreateTagInput, type CreateTagPayload, type Tag } from "../types";
import { EmptyTagLibrary } from "./tag-picker";

export function TagManager() {
  const tags = useTags();
  const del = useDeleteTag();
  const [createOpen, setCreateOpen] = useState(false);

  const library = tags.data ?? [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Journal"
        description="Manage your tag library. Open a trade to write its journal entry."
        actions={
          <Button onClick={() => setCreateOpen(true)}>
            <Plus className="h-4 w-4" />
            New tag
          </Button>
        }
      />

      <QueryBoundary
        isLoading={tags.isLoading}
        isError={tags.isError}
        error={tags.error}
        onRetry={() => tags.refetch()}
        isEmpty={library.length === 0}
        emptyFallback={<EmptyTagLibrary onCreate={() => setCreateOpen(true)} />}
      >
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {library.map((tag: Tag) => (
            <Card key={tag.id} className="flex items-center justify-between p-3">
              <div className="flex items-center gap-2">
                <span
                  className="h-3 w-3 rounded-full"
                  style={{ backgroundColor: tag.color }}
                />
                <span className="text-sm font-medium">{tag.name}</span>
                {tag.category && (
                  <span className="text-xs text-muted-foreground">· {tag.category}</span>
                )}
              </div>
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8 text-muted-foreground hover:text-destructive"
                aria-label={`Delete ${tag.name}`}
                onClick={() => del.mutate(tag.id)}
                disabled={del.isPending}
              >
                <Trash2 className="h-4 w-4" />
              </Button>
            </Card>
          ))}
        </div>
      </QueryBoundary>

      <CreateTagDialog open={createOpen} onOpenChange={setCreateOpen} />
    </div>
  );
}

function CreateTagDialog({
  open,
  onOpenChange,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const create = useCreateTag();
  const {
    register,
    handleSubmit,
    reset,
    watch,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<CreateTagInput>({
    resolver: zodResolver(createTagSchema),
    defaultValues: { color: "#3b82f6" },
  });

  const color = watch("color") ?? "#3b82f6";

  async function onSubmit(values: CreateTagInput) {
    try {
      await create.mutateAsync(values as CreateTagPayload);
      reset({ color: "#3b82f6" });
      onOpenChange(false);
    } catch {
      // surfaced below
    }
  }

  const topError = create.error instanceof ApiError ? create.error.message : undefined;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle>New tag</DialogTitle>
        </DialogHeader>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <AuthError message={topError} />
          <FormField label="Name" placeholder="e.g. Breakout" error={errors.name?.message} {...register("name")} />
          <FormField
            label="Category"
            placeholder="Optional — e.g. Setup"
            error={errors.category?.message}
            {...register("category")}
          />
          <div className="space-y-1.5">
            <Label htmlFor="color">Colour</Label>
            <div className="flex items-center gap-3">
              <input
                id="color"
                type="color"
                className="h-9 w-12 cursor-pointer rounded border border-input bg-transparent"
                value={color}
                onChange={(e) => setValue("color", e.target.value)}
              />
              <Input
                aria-label="Hex colour"
                className="w-32"
                {...register("color")}
              />
            </div>
            {errors.color && <p className="text-xs text-destructive">{errors.color.message}</p>}
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Cancel
            </Button>
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Creating…" : "Create tag"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
