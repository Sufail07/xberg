"use client";

import { useState } from "react";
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
import { ApiError } from "@/lib/api/errors";
import { AuthError } from "@/features/auth/components/auth-error";
import { useCreateAccount } from "../hooks";
import {
  ACCOUNT_TYPES,
  BROKER_PLATFORMS,
  CURRENCIES,
  PLATFORM_LABELS,
  SYNCABLE_PLATFORMS,
  createAccountSchema,
  type CreateAccountInput,
  type CredentialsInput,
} from "../types";
import { CredentialsFields } from "./credentials-fields";

const platformOptions = BROKER_PLATFORMS.map((p) => ({
  value: p,
  label: PLATFORM_LABELS[p],
}));
const typeOptions = ACCOUNT_TYPES.map((t) => ({ value: t, label: t === "live" ? "Live" : "Demo" }));
const currencyOptions = CURRENCIES.map((c) => ({ value: c, label: c }));

export function CreateAccountDialog({
  open,
  onOpenChange,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const create = useCreateAccount();
  const [credentials, setCredentials] = useState<CredentialsInput>({});

  const {
    register,
    handleSubmit,
    watch,
    reset,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<CreateAccountInput>({
    resolver: zodResolver(createAccountSchema),
    defaultValues: {
      platform: "manual",
      account_type: "live",
      currency: "USD",
      initial_balance: 0,
    },
  });

  const platform = watch("platform");
  const isSyncable = SYNCABLE_PLATFORMS.includes(platform);

  async function onSubmit(values: CreateAccountInput) {
    try {
      await create.mutateAsync({
        input: values,
        // Only send credentials for syncable platforms; manual accounts must not.
        credentials: isSyncable ? credentials : undefined,
      });
      reset();
      setCredentials({});
      onOpenChange(false);
    } catch (err) {
      if (err instanceof ApiError && err.fieldErrors) {
        for (const [field, message] of Object.entries(err.fieldErrors)) {
          setError(field as keyof CreateAccountInput, { message });
        }
      }
    }
  }

  const topError =
    create.error instanceof ApiError && !create.error.fieldErrors
      ? create.error.code === "account_limit_reached"
        ? "You've reached your plan's account limit. Upgrade to add more."
        : create.error.message
      : undefined;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>Add trading account</DialogTitle>
          <DialogDescription>
            Connect a broker to sync trades, or track a manual account.
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <AuthError message={topError} />

          <FormField
            label="Account name"
            placeholder="e.g. FTMO Challenge"
            error={errors.name?.message}
            {...register("name")}
          />

          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-1.5">
              <Label htmlFor="platform">Platform</Label>
              <Select id="platform" options={platformOptions} {...register("platform")} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="account_type">Type</Label>
              <Select id="account_type" options={typeOptions} {...register("account_type")} />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-1.5">
              <Label htmlFor="currency">Currency</Label>
              <Select id="currency" options={currencyOptions} {...register("currency")} />
            </div>
            <FormField
              label="Initial balance"
              type="number"
              step="0.01"
              min="0"
              error={errors.initial_balance?.message}
              {...register("initial_balance")}
            />
          </div>

          {isSyncable && (
            <>
              <FormField
                label="Server"
                placeholder="e.g. Broker-Live01"
                hint="Optional — the broker server name"
                error={errors.server?.message}
                {...register("server")}
              />
              <CredentialsFields
                onChange={setCredentials}
                description="Stored encrypted and never shown again. Leave blank to add later."
              />
            </>
          )}

          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
            >
              Cancel
            </Button>
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Creating…" : "Create account"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
