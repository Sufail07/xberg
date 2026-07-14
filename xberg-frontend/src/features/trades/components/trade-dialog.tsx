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
import { useAccounts } from "@/features/trading-accounts";
import { useCreateTrade, useUpdateTrade } from "../hooks";
import {
  TRADE_DIRECTIONS,
  TRADE_STATUSES,
  createTradeSchema,
  updateTradeSchema,
  type CreateTradePayload,
  type Trade,
} from "../types";

const directionOptions = TRADE_DIRECTIONS.map((d) => ({
  value: d,
  label: d[0]!.toUpperCase() + d.slice(1),
}));
const statusOptions = TRADE_STATUSES.map((s) => ({
  value: s,
  label: s[0]!.toUpperCase() + s.slice(1),
}));

export function TradeDialog({
  trade,
  open,
  onOpenChange,
}: {
  /** Present = edit mode; null = create. */
  trade: Trade | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const isEdit = !!trade;
  const accounts = useAccounts();
  const create = useCreateTrade();
  const update = useUpdateTrade();

  const {
    register,
    handleSubmit,
    reset,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<CreateTradePayload>({
    resolver: zodResolver(isEdit ? updateTradeSchema : createTradeSchema) as never,
    values: trade
      ? {
          account_id: trade.account_id,
          symbol: trade.symbol,
          direction: trade.direction,
          status: trade.status,
          position_size: trade.position_size,
          entry_price: trade.entry_price ?? undefined,
          exit_price: trade.exit_price ?? undefined,
          stop_loss: trade.stop_loss ?? undefined,
          take_profit: trade.take_profit ?? undefined,
          commission: trade.commission,
          swap: trade.swap,
        }
      : undefined,
    defaultValues: { direction: "long", status: "closed", commission: 0, swap: 0 },
  });

  const accountOptions = (accounts.data ?? []).map((a) => ({ value: a.id, label: a.name }));

  async function onSubmit(values: CreateTradePayload) {
    try {
      const payload = values;
      if (isEdit && trade) {
        await update.mutateAsync({ id: trade.id, input: payload });
      } else {
        await create.mutateAsync(payload);
      }
      reset();
      onOpenChange(false);
    } catch (err) {
      if (err instanceof ApiError && err.fieldErrors) {
        for (const [field, message] of Object.entries(err.fieldErrors)) {
          setError(field as keyof CreateTradePayload, { message });
        }
      }
    }
  }

  const mutation = isEdit ? update : create;
  const topError =
    mutation.error instanceof ApiError && !mutation.error.fieldErrors
      ? mutation.error.message
      : undefined;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[92vh] overflow-y-auto sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>{isEdit ? "Edit trade" : "Add trade"}</DialogTitle>
          <DialogDescription>
            {isEdit
              ? "Update this trade. P&L and R-multiple are recomputed server-side."
              : "Log a trade manually. Leave exit blank for an open position."}
          </DialogDescription>
        </DialogHeader>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
          <AuthError message={topError} />

          {!isEdit && (
            <div className="space-y-1.5">
              <Label htmlFor="account_id">Account</Label>
              <Select
                id="account_id"
                options={[{ value: "", label: "Select account…" }, ...accountOptions]}
                error={!!errors.account_id}
                {...register("account_id")}
              />
              {errors.account_id && (
                <p className="text-xs text-destructive">{errors.account_id.message}</p>
              )}
            </div>
          )}

          <div className="grid grid-cols-2 gap-3">
            <FormField
              label="Symbol"
              placeholder="e.g. EURUSD"
              error={errors.symbol?.message}
              {...register("symbol")}
            />
            <FormField
              label="Position size"
              type="number"
              step="any"
              error={errors.position_size?.message}
              {...register("position_size")}
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div className="space-y-1.5">
              <Label htmlFor="direction">Direction</Label>
              <Select id="direction" options={directionOptions} {...register("direction")} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="status">Status</Label>
              <Select id="status" options={statusOptions} {...register("status")} />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <FormField
              label="Entry price"
              type="number"
              step="any"
              error={errors.entry_price?.message}
              {...register("entry_price")}
            />
            <FormField
              label="Exit price"
              type="number"
              step="any"
              hint="Blank = still open"
              error={errors.exit_price?.message}
              {...register("exit_price")}
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <FormField
              label="Stop loss"
              type="number"
              step="any"
              error={errors.stop_loss?.message}
              {...register("stop_loss")}
            />
            <FormField
              label="Take profit"
              type="number"
              step="any"
              error={errors.take_profit?.message}
              {...register("take_profit")}
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <FormField
              label="Commission"
              type="number"
              step="any"
              error={errors.commission?.message}
              {...register("commission")}
            />
            <FormField
              label="Swap"
              type="number"
              step="any"
              error={errors.swap?.message}
              {...register("swap")}
            />
          </div>

          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Cancel
            </Button>
            <Button type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Saving…" : isEdit ? "Save changes" : "Add trade"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
