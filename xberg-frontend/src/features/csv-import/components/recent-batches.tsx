"use client";

import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { DataTable, type Column } from "@/components/shared/data-table";
import { EmptyState } from "@/components/shared/empty-state";
import { Skeleton } from "@/components/ui/skeleton";
import { formatDate, formatNumber } from "@/lib/utils/format";
import { useBatches } from "../hooks";
import type { BatchSummary } from "../types";

/** Map a backend batch status to a badge variant. */
function statusVariant(status: string): "default" | "profit" | "loss" | "outline" {
  switch (status) {
    case "committed":
    case "imported":
      return "profit";
    case "failed":
    case "error":
      return "loss";
    case "staged":
    case "pending":
      return "default";
    default:
      return "outline";
  }
}

/**
 * History of prior import batches for the workspace. Read-only: a compact log so
 * the user can confirm past imports without leaving the page.
 */
export function RecentBatches() {
  const { data, isLoading, isError } = useBatches();

  const columns: Column<BatchSummary>[] = [
    {
      header: "File",
      cell: (b) => <span className="font-medium">{b.filename}</span>,
    },
    {
      header: "Status",
      cell: (b) => (
        <Badge variant={statusVariant(b.status)} className="capitalize">
          {b.status}
        </Badge>
      ),
    },
    { header: "Rows", numeric: true, cell: (b) => formatNumber(b.total_rows) },
    { header: "Imported", numeric: true, cell: (b) => formatNumber(b.imported_rows) },
    { header: "Duplicates", numeric: true, cell: (b) => formatNumber(b.duplicate_rows) },
    { header: "Date", numeric: true, cell: (b) => formatDate(b.created_at) },
  ];

  return (
    <div className="space-y-3">
      <h2 className="text-sm font-medium">Recent imports</h2>

      {isLoading ? (
        <div className="space-y-2">
          <Skeleton className="h-10 w-full" />
          <Skeleton className="h-10 w-full" />
          <Skeleton className="h-10 w-full" />
        </div>
      ) : isError ? (
        <Card className="p-6">
          <EmptyState
            title="Couldn't load recent imports"
            description="Something went wrong fetching your import history. Try again shortly."
          />
        </Card>
      ) : (
        <DataTable
          columns={columns}
          rows={data ?? []}
          rowKey={(b) => b.id}
          emptyState={
            <EmptyState
              title="No imports yet"
              description="Committed CSV imports will appear here."
              className="border-0 bg-transparent"
            />
          }
        />
      )}
    </div>
  );
}
