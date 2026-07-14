"use client";

import { DataTable, type Column } from "@/components/shared/data-table";
import { cn } from "@/lib/utils";
import { formatMoney, formatPercent, formatRatio } from "@/lib/utils/format";
import type { BreakdownRow } from "../types";

/**
 * Breakdown table. `compact` trims to the essential columns and uses compact
 * money so it fits the narrow left cockpit column without clipping.
 */
export function BreakdownTable({
  rows,
  compact = false,
}: {
  rows: BreakdownRow[];
  compact?: boolean;
}) {
  const pnlCell = (r: BreakdownRow) => (
    <span className={cn(r.net_pnl > 0 ? "text-profit" : r.net_pnl < 0 ? "text-loss" : "")}>
      {formatMoney(r.net_pnl, "USD", { signed: true, compact })}
    </span>
  );

  const columns: Column<BreakdownRow>[] = compact
    ? [
        { header: "Name", cell: (r) => <span className="font-medium">{r.label}</span> },
        { header: "Trades", numeric: true, cell: (r) => r.trades },
        { header: "Win", numeric: true, cell: (r) => formatPercent(r.win_rate, 0) },
        { header: "Net P&L", numeric: true, cell: pnlCell },
      ]
    : [
        { header: "Name", cell: (r) => <span className="font-medium">{r.label}</span> },
        { header: "Trades", numeric: true, cell: (r) => r.trades },
        { header: "Win rate", numeric: true, cell: (r) => formatPercent(r.win_rate) },
        {
          header: "Profit factor",
          numeric: true,
          cell: (r) => (r.profit_factor != null ? formatRatio(r.profit_factor) : "—"),
        },
        { header: "Net P&L", numeric: true, cell: pnlCell },
      ];

  return <DataTable columns={columns} rows={rows} rowKey={(r) => r.key} />;
}
