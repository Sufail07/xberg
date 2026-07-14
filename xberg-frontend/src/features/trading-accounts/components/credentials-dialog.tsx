"use client";

import { useState } from "react";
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
import { useUpdateCredentials } from "../hooks";
import type { Account, CredentialsInput } from "../types";
import { CredentialsFields } from "./credentials-fields";

export function CredentialsDialog({
  account,
  open,
  onOpenChange,
}: {
  account: Account | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const update = useUpdateCredentials();
  const [credentials, setCredentials] = useState<CredentialsInput>({});

  if (!account) return null;

  async function onSave() {
    if (Object.keys(credentials).length === 0) return;
    try {
      await update.mutateAsync({ id: account!.id, credentials });
      onOpenChange(false);
    } catch {
      // Error surfaced below.
    }
  }

  const topError = update.error instanceof ApiError ? update.error.message : undefined;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>
            {account.has_credentials ? "Replace" : "Add"} broker credentials
          </DialogTitle>
          <DialogDescription>
            For {account.name}. Credentials are encrypted and never displayed — this
            replaces the whole set.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          <AuthError message={topError} />
          {/* key forces a fresh blank editor each time the dialog opens */}
          <CredentialsFields key={account.id} onChange={setCredentials} />
        </div>

        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button
            type="button"
            onClick={onSave}
            disabled={update.isPending || Object.keys(credentials).length === 0}
          >
            {update.isPending ? "Saving…" : "Save credentials"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
