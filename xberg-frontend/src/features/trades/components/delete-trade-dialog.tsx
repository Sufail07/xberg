"use client";

import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { AuthError } from "@/features/auth/components/auth-error";
import { ApiError } from "@/lib/api/errors";
import { useDeleteTrade } from "../hooks";
import type { Trade } from "../types";

export function DeleteTradeDialog({
  trade,
  open,
  onOpenChange,
}: {
  trade: Trade | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const del = useDeleteTrade();
  if (!trade) return null;

  async function onConfirm() {
    try {
      await del.mutateAsync(trade!.id);
      onOpenChange(false);
    } catch {
      // surfaced below
    }
  }

  const topError = del.error instanceof ApiError ? del.error.message : undefined;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle>Delete trade</DialogTitle>
          <DialogDescription>
            Delete the <span className="font-medium text-foreground">{trade.symbol}</span>{" "}
            {trade.direction} trade? Its journal entry is removed too. This can&apos;t be undone.
          </DialogDescription>
        </DialogHeader>
        <AuthError message={topError} />
        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button
            type="button"
            variant="destructive"
            onClick={onConfirm}
            disabled={del.isPending}
          >
            {del.isPending ? "Deleting…" : "Delete trade"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
