"use client";

import { useState } from "react";
import { MoreHorizontal, KeyRound, Pencil, Trash2, Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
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
import { formatMoney } from "@/lib/utils/format";
import { Wallet } from "lucide-react";
import { useAccounts, usePortfolio } from "../hooks";
import { PLATFORM_LABELS, type Account } from "../types";
import { SyncStatusBadge } from "./sync-status-badge";
import { PortfolioSummary } from "./portfolio-summary";
import { CreateAccountDialog } from "./create-account-dialog";
import { EditAccountDialog } from "./edit-account-dialog";
import { CredentialsDialog } from "./credentials-dialog";
import { DeleteAccountDialog } from "./delete-account-dialog";

type DialogKind = "edit" | "credentials" | "delete" | null;

export function AccountsView() {
  const accounts = useAccounts();
  const portfolio = usePortfolio();

  const [createOpen, setCreateOpen] = useState(false);
  const [selected, setSelected] = useState<Account | null>(null);
  const [dialog, setDialog] = useState<DialogKind>(null);

  function openDialog(kind: DialogKind, account: Account) {
    setSelected(account);
    setDialog(kind);
  }

  const rows = accounts.data ?? [];

  const columns: Column<Account>[] = [
    {
      header: "Account",
      cell: (a) => (
        <div className="flex flex-col">
          <span className="font-medium">{a.name}</span>
          <span className="text-xs text-muted-foreground">
            {PLATFORM_LABELS[a.platform]}
            {a.server ? ` · ${a.server}` : ""}
          </span>
        </div>
      ),
    },
    {
      header: "Type",
      cell: (a) => (
        <Badge variant="outline" className="capitalize">
          {a.account_type}
        </Badge>
      ),
    },
    { header: "Currency", cell: (a) => a.currency },
    {
      header: "Balance",
      numeric: true,
      cell: (a) => formatMoney(a.current_balance, a.currency),
    },
    {
      header: "P&L",
      numeric: true,
      cell: (a) => {
        const pnl = a.current_balance - a.initial_balance;
        const tone = pnl > 0 ? "text-profit" : pnl < 0 ? "text-loss" : "";
        return (
          <span className={tone}>
            {formatMoney(pnl, a.currency, { signed: true })}
          </span>
        );
      },
    },
    { header: "Sync", cell: (a) => <SyncStatusBadge status={a.sync_status} /> },
    {
      header: "",
      className: "w-10",
      cell: (a) => (
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button
              variant="ghost"
              size="icon"
              className="h-8 w-8"
              aria-label={`Actions for ${a.name}`}
              onClick={(e) => e.stopPropagation()}
            >
              <MoreHorizontal className="h-4 w-4" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem onSelect={() => openDialog("edit", a)}>
              <Pencil />
              Edit
            </DropdownMenuItem>
            <DropdownMenuItem onSelect={() => openDialog("credentials", a)}>
              <KeyRound />
              {a.has_credentials ? "Replace credentials" : "Add credentials"}
            </DropdownMenuItem>
            <DropdownMenuItem
              onSelect={() => openDialog("delete", a)}
              className="text-destructive focus:text-destructive"
            >
              <Trash2 />
              Delete
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      ),
    },
  ];

  return (
    <div>
      <PageHeader
        title="Trading accounts"
        description="Connect brokers to auto-sync, or track accounts manually."
        actions={
          <Button onClick={() => setCreateOpen(true)}>
            <Plus className="h-4 w-4" />
            Add account
          </Button>
        }
      />

      {portfolio.data && portfolio.data.account_count > 0 && (
        <div className="mb-6">
          <PortfolioSummary
            totals={portfolio.data.totals_by_currency}
            accountCount={portfolio.data.account_count}
          />
        </div>
      )}

      <QueryBoundary
        isLoading={accounts.isLoading}
        isError={accounts.isError}
        error={accounts.error}
        onRetry={() => accounts.refetch()}
        isEmpty={rows.length === 0}
        emptyFallback={
          <EmptyState
            icon={Wallet}
            title="No trading accounts yet"
            description="Add your first account to start importing or syncing trades."
            action={
              <Button onClick={() => setCreateOpen(true)}>
                <Plus className="h-4 w-4" />
                Add account
              </Button>
            }
          />
        }
      >
        <DataTable columns={columns} rows={rows} rowKey={(a) => a.id} />
      </QueryBoundary>

      <CreateAccountDialog open={createOpen} onOpenChange={setCreateOpen} />
      <EditAccountDialog
        account={selected}
        open={dialog === "edit"}
        onOpenChange={(o) => setDialog(o ? "edit" : null)}
      />
      <CredentialsDialog
        account={selected}
        open={dialog === "credentials"}
        onOpenChange={(o) => setDialog(o ? "credentials" : null)}
      />
      <DeleteAccountDialog
        account={selected}
        open={dialog === "delete"}
        onOpenChange={(o) => setDialog(o ? "delete" : null)}
      />
    </div>
  );
}
