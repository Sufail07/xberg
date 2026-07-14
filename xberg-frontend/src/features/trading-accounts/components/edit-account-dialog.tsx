"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { FormField } from "@/features/auth/components/form-field";
import { AuthError } from "@/features/auth/components/auth-error";
import { ApiError } from "@/lib/api/errors";
import { useUpdateAccount } from "../hooks";
import {
  ACCOUNT_TYPES,
  CURRENCIES,
  updateAccountSchema,
  type Account,
  type UpdateAccountInput,
} from "../types";

const typeOptions = ACCOUNT_TYPES.map((t) => ({ value: t, label: t === "live" ? "Live" : "Demo" }));
const currencyOptions = CURRENCIES.map((c) => ({ value: c, label: c }));

export function EditAccountDialog({
  account,
  open,
  onOpenChange,
}: {
  account: Account | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const update = useUpdateAccount();

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<UpdateAccountInput>({
    resolver: zodResolver(updateAccountSchema),
    values: account
      ? {
          name: account.name,
          account_type: account.account_type,
          currency: account.currency,
          current_balance: account.current_balance,
          server: account.server ?? "",
        }
      : undefined,
  });

  if (!account) return null;

  async function onSubmit(values: UpdateAccountInput) {
    try {
      await update.mutateAsync({ id: account!.id, input: values });
      onOpenChange(false);
    } catch (err) {
      if (err instanceof ApiError && err.fieldErrors) {
        for (const [field, message] of Object.entries(err.fieldErrors)) {
          setError(field as keyof UpdateAccountInput, { message });
        }
      }
    }
  }

  const topError =
    update.error instanceof ApiError && !update.error.fieldErrors
      ? update.error.message
      : undefined;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Edit account</DialogTitle>
          <DialogDescription>Update details for {account.name}.</DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <AuthError message={topError} />

          <FormField label="Account name" error={errors.name?.message} {...register("name")} />

          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-1.5">
              <Label htmlFor="edit_type">Type</Label>
              <Select id="edit_type" options={typeOptions} {...register("account_type")} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="edit_currency">Currency</Label>
              <Select id="edit_currency" options={currencyOptions} {...register("currency")} />
            </div>
          </div>

          <FormField
            label="Current balance"
            type="number"
            step="0.01"
            error={errors.current_balance?.message}
            {...register("current_balance")}
          />
          <FormField
            label="Server"
            hint="Optional"
            error={errors.server?.message}
            {...register("server")}
          />

          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Cancel
            </Button>
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Saving…" : "Save changes"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
