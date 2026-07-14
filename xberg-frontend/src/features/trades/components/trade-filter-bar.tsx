"use client";

import { Search, X } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { useAccounts } from "@/features/trading-accounts";
import {
  TRADE_DIRECTIONS,
  TRADE_OUTCOMES,
  TRADE_STATUSES,
  type TradeFilter,
} from "../types";

const ANY = "";

interface TradeFilterBarProps {
  filter: TradeFilter;
  onChange: (patch: Partial<TradeFilter>) => void;
  onReset: () => void;
}

export function TradeFilterBar({ filter, onChange, onReset }: TradeFilterBarProps) {
  const accounts = useAccounts();

  const accountOptions = [
    { value: ANY, label: "All accounts" },
    ...(accounts.data ?? []).map((a) => ({ value: a.id, label: a.name })),
  ];

  const hasActive =
    !!filter.account_id ||
    !!filter.direction ||
    !!filter.status ||
    !!filter.outcome ||
    !!filter.search;

  return (
    <div className="flex flex-wrap items-center gap-2">
      <div className="relative min-w-[200px] flex-1">
        <Search className="pointer-events-none absolute left-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search symbol…"
          className="pl-8"
          value={filter.search ?? ""}
          onChange={(e) => onChange({ search: e.target.value || undefined, page: 1 })}
        />
      </div>

      <Select
        aria-label="Account"
        className="w-auto min-w-[150px]"
        options={accountOptions}
        value={filter.account_id ?? ANY}
        onChange={(e) => onChange({ account_id: e.target.value || undefined, page: 1 })}
      />

      <Select
        aria-label="Direction"
        className="w-auto"
        options={[
          { value: ANY, label: "Any direction" },
          ...TRADE_DIRECTIONS.map((d) => ({ value: d, label: d[0]!.toUpperCase() + d.slice(1) })),
        ]}
        value={filter.direction ?? ANY}
        onChange={(e) =>
          onChange({ direction: (e.target.value || undefined) as TradeFilter["direction"], page: 1 })
        }
      />

      <Select
        aria-label="Status"
        className="w-auto"
        options={[
          { value: ANY, label: "Any status" },
          ...TRADE_STATUSES.map((s) => ({ value: s, label: s[0]!.toUpperCase() + s.slice(1) })),
        ]}
        value={filter.status ?? ANY}
        onChange={(e) =>
          onChange({ status: (e.target.value || undefined) as TradeFilter["status"], page: 1 })
        }
      />

      <Select
        aria-label="Outcome"
        className="w-auto"
        options={[
          { value: ANY, label: "Any outcome" },
          ...TRADE_OUTCOMES.map((o) => ({ value: o, label: o[0]!.toUpperCase() + o.slice(1) })),
        ]}
        value={filter.outcome ?? ANY}
        onChange={(e) =>
          onChange({ outcome: (e.target.value || undefined) as TradeFilter["outcome"], page: 1 })
        }
      />

      {hasActive && (
        <Button variant="ghost" size="sm" onClick={onReset}>
          <X className="h-4 w-4" />
          Clear
        </Button>
      )}
    </div>
  );
}
