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
import { useDeleteAccount } from "../hooks";
import type { Account } from "../types";

export function DeleteAccountDialog({
  account,
  open,
  onOpenChange,
}: {
  account: Account | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const del = useDeleteAccount();
  if (!account) return null;

  async function onConfirm() {
    try {
      await del.mutateAsync(account!.id);
      onOpenChange(false);
    } catch {
      // Error surfaced below.
    }
  }

  const topError = del.error instanceof ApiError ? del.error.message : undefined;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle>Delete account</DialogTitle>
          <DialogDescription>
            Delete <span className="font-medium text-foreground">{account.name}</span>? Its
            trades and history are retained but the account will be removed from your
            portfolio. This can&apos;t be undone.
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
            {del.isPending ? "Deleting…" : "Delete account"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
