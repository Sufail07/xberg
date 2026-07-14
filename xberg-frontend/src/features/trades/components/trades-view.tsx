"use client";

import { useMemo, useState } from "react";
import {
  ChevronDown,
  ChevronUp,
  MoreHorizontal,
  NotebookPen,
  Pencil,
  Plus,
  Trash2,
  LineChart,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { DataTable, type Column } from "@/components/shared/data-table";
import { EmptyState } from "@/components/shared/empty-state";
import { QueryBoundary } from "@/components/shared/query-boundary";
import { PageHeader } from "@/components/shared/page-header";
import { cn } from "@/lib/utils";
import { formatDateTime, formatDuration, formatMoney, formatRatio } from "@/lib/utils/format";
import { JournalDrawer } from "@/features/journal/components";
import { useTrades, useTradeStats } from "../hooks";
import { SOURCE_LABELS, type SortableField, type Trade, type TradeFilter } from "../types";
import { DirectionBadge } from "./trade-badges";
import { TradeStatsRow } from "./trade-stats-row";
import { TradeFilterBar } from "./trade-filter-bar";
import { TradeDialog } from "./trade-dialog";
import { DeleteTradeDialog } from "./delete-trade-dialog";

const DEFAULT_FILTER: TradeFilter = { page: 1, size: 25, sort: "-entry_time" };

/** Parse the current sort string into {field, dir} for header rendering. */
function parseSort(sort?: string): { field: string; desc: boolean } {
  const raw = sort?.split(",")[0] ?? "-entry_time";
  return raw.startsWith("-")
    ? { field: raw.slice(1), desc: true }
    : { field: raw, desc: false };
}

export function TradesView() {
  const [filter, setFilter] = useState<TradeFilter>(DEFAULT_FILTER);
  const [dialogTrade, setDialogTrade] = useState<Trade | null>(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [deleteTrade, setDeleteTrade] = useState<Trade | null>(null);
  const [journalTradeId, setJournalTradeId] = useState<string | null>(null);

  const trades = useTrades(filter);
  const stats = useTradeStats(filter);

  const sort = parseSort(filter.sort);
  const rows = trades.data?.items ?? [];
  const meta = trades.data?.meta;

  function patch(p: Partial<TradeFilter>) {
    setFilter((f) => ({ ...f, ...p }));
  }

  function toggleSort(field: SortableField) {
    const desc = sort.field === field ? !sort.desc : true;
    patch({ sort: `${desc ? "-" : ""}${field}`, page: 1 });
  }

  function openCreate() {
    setDialogTrade(null);
    setDialogOpen(true);
  }
  function openEdit(t: Trade) {
    setDialogTrade(t);
    setDialogOpen(true);
  }

  const sortHeader = (label: string, field: SortableField, numeric = false) => (
    <button
      type="button"
      onClick={() => toggleSort(field)}
      className={cn(
        "inline-flex items-center gap-1 hover:text-foreground",
        numeric && "flex-row-reverse",
      )}
    >
      {label}
      {sort.field === field &&
        (sort.desc ? <ChevronDown className="h-3 w-3" /> : <ChevronUp className="h-3 w-3" />)}
    </button>
  );

  const columns: Column<Trade>[] = useMemo(
    () => [
      {
        header: sortHeader("Symbol", "symbol"),
        cell: (t) => (
          <div className="flex flex-col">
            <span className="font-medium">{t.symbol}</span>
            <span className="text-xs text-muted-foreground">{SOURCE_LABELS[t.source]}</span>
          </div>
        ),
      },
      { header: "Side", cell: (t) => <DirectionBadge direction={t.direction} /> },
      {
        header: sortHeader("Size", "position_size", true),
        numeric: true,
        cell: (t) => formatRatio(t.position_size),
      },
      {
        header: sortHeader("Entry", "entry_time"),
        cell: (t) => (
          <span className="whitespace-nowrap text-muted-foreground">
            {formatDateTime(t.entry_time)}
          </span>
        ),
      },
      {
        header: "Hold",
        cell: (t) => (
          <span className="text-muted-foreground">{formatDuration(t.hold_duration_seconds)}</span>
        ),
      },
      {
        header: sortHeader("R", "r_multiple", true),
        numeric: true,
        cell: (t) => (t.r_multiple != null ? `${formatRatio(t.r_multiple)}R` : "—"),
      },
      {
        header: sortHeader("P&L", "pnl", true),
        numeric: true,
        cell: (t) => (
          <span className={cn(t.pnl > 0 ? "text-profit" : t.pnl < 0 ? "text-loss" : "")}>
            {formatMoney(t.pnl, "USD", { signed: true })}
          </span>
        ),
      },
      {
        header: "",
        className: "w-10",
        cell: (t) => (
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8"
                aria-label={`Actions for ${t.symbol}`}
                onClick={(e) => e.stopPropagation()}
              >
                <MoreHorizontal className="h-4 w-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem onSelect={() => setJournalTradeId(t.id)}>
                <NotebookPen />
                Journal
              </DropdownMenuItem>
              <DropdownMenuItem onSelect={() => openEdit(t)}>
                <Pencil />
                Edit
              </DropdownMenuItem>
              <DropdownMenuItem
                onSelect={() => setDeleteTrade(t)}
                className="text-destructive focus:text-destructive"
              >
                <Trash2 />
                Delete
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        ),
      },
    ],
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [sort.field, sort.desc],
  );

  return (
    <div className="space-y-6">
      <PageHeader
        title="Trades"
        description="Every position, enriched with P&L and R-multiple."
        actions={
          <Button onClick={openCreate}>
            <Plus className="h-4 w-4" />
            Add trade
          </Button>
        }
      />

      <TradeStatsRow stats={stats.data} isLoading={stats.isLoading} />

      <TradeFilterBar
        filter={filter}
        onChange={patch}
        onReset={() => setFilter(DEFAULT_FILTER)}
      />

      <QueryBoundary
        isLoading={trades.isLoading}
        isError={trades.isError}
        error={trades.error}
        onRetry={() => trades.refetch()}
        isEmpty={rows.length === 0}
        emptyFallback={
          <EmptyState
            icon={LineChart}
            title="No trades match"
            description="Adjust filters, import a CSV, or log a trade manually."
            action={
              <Button onClick={openCreate}>
                <Plus className="h-4 w-4" />
                Add trade
              </Button>
            }
          />
        }
      >
        <DataTable
          columns={columns}
          rows={rows}
          rowKey={(t) => t.id}
          onRowClick={(t) => setJournalTradeId(t.id)}
        />
        {meta && meta.pages > 1 && (
          <div className="flex items-center justify-between pt-3 text-sm text-muted-foreground">
            <span className="tabular-nums">
              Page {meta.page} of {meta.pages} · {meta.total} trades
            </span>
            <div className="flex gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={meta.page <= 1}
                onClick={() => patch({ page: meta.page - 1 })}
              >
                Previous
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={meta.page >= meta.pages}
                onClick={() => patch({ page: meta.page + 1 })}
              >
                Next
              </Button>
            </div>
          </div>
        )}
      </QueryBoundary>

      <TradeDialog trade={dialogTrade} open={dialogOpen} onOpenChange={setDialogOpen} />
      <DeleteTradeDialog
        trade={deleteTrade}
        open={!!deleteTrade}
        onOpenChange={(o) => !o && setDeleteTrade(null)}
      />
      <JournalDrawer
        tradeId={journalTradeId}
        open={!!journalTradeId}
        onOpenChange={(o) => !o && setJournalTradeId(null)}
      />
    </div>
  );
}
