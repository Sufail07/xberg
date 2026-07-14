"use client";

import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { X } from "lucide-react";
import { useAccounts } from "@/features/trading-accounts";
import type { AnalyticsFilter } from "../types";

interface AnalyticsFilterBarProps {
  filter: AnalyticsFilter;
  onChange: (patch: Partial<AnalyticsFilter>) => void;
  onReset: () => void;
}

export function AnalyticsFilterBar({ filter, onChange, onReset }: AnalyticsFilterBarProps) {
  const accounts = useAccounts();
  const accountOptions = [
    { value: "", label: "All accounts" },
    ...(accounts.data ?? []).map((a) => ({ value: a.id, label: a.name })),
  ];

  const hasActive = !!filter.account_id || !!filter.date_from || !!filter.date_to;

  return (
    <div className="flex flex-wrap items-end gap-3">
      <div className="space-y-1.5">
        <Label htmlFor="af-account" className="text-xs text-muted-foreground">
          Account
        </Label>
        <Select
          id="af-account"
          className="min-w-[160px]"
          options={accountOptions}
          value={filter.account_id ?? ""}
          onChange={(e) => onChange({ account_id: e.target.value || undefined })}
        />
      </div>
      <div className="space-y-1.5">
        <Label htmlFor="af-from" className="text-xs text-muted-foreground">
          From
        </Label>
        <Input
          id="af-from"
          type="date"
          className="w-auto"
          value={filter.date_from?.slice(0, 10) ?? ""}
          onChange={(e) =>
            onChange({ date_from: e.target.value ? `${e.target.value}T00:00:00` : undefined })
          }
        />
      </div>
      <div className="space-y-1.5">
        <Label htmlFor="af-to" className="text-xs text-muted-foreground">
          To
        </Label>
        <Input
          id="af-to"
          type="date"
          className="w-auto"
          value={filter.date_to?.slice(0, 10) ?? ""}
          onChange={(e) =>
            onChange({ date_to: e.target.value ? `${e.target.value}T23:59:59` : undefined })
          }
        />
      </div>
      {hasActive && (
        <Button variant="ghost" size="sm" onClick={onReset}>
          <X className="h-4 w-4" />
          Clear
        </Button>
      )}
    </div>
  );
}
