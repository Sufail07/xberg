import * as React from "react";
import { cn } from "@/lib/utils";

export interface Column<T> {
  /** Header label. */
  header: React.ReactNode;
  /** Cell renderer for a row. */
  cell: (row: T) => React.ReactNode;
  /** Optional className applied to both header and cells (e.g. alignment). */
  className?: string;
  /** Right-align numeric columns (also enables tabular-nums). */
  numeric?: boolean;
}

interface DataTableProps<T> {
  columns: Column<T>[];
  rows: T[];
  /** Stable row key extractor. */
  rowKey: (row: T, index: number) => string;
  /** Optional per-row click. */
  onRowClick?: (row: T) => void;
  className?: string;
  /** Rendered in the tbody when there are no rows. */
  emptyState?: React.ReactNode;
}

/**
 * Minimal, dependency-free table with the soft-black hairline treatment.
 * Heavier needs (sorting/virtualisation) can swap in @tanstack/react-table
 * later without changing call sites much.
 */
export function DataTable<T>({
  columns,
  rows,
  rowKey,
  onRowClick,
  className,
  emptyState,
}: DataTableProps<T>) {
  return (
    <div
      className={cn(
        "overflow-hidden rounded-lg border border-border",
        className,
      )}
    >
      <table className="w-full border-collapse text-sm">
        <thead>
          <tr className="border-b border-border bg-card/60">
            {columns.map((col, i) => (
              <th
                key={i}
                className={cn(
                  "px-4 py-2.5 text-left text-[11px] font-medium uppercase tracking-wide text-muted-foreground",
                  col.numeric && "text-right",
                  col.className,
                )}
              >
                {col.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 && emptyState ? (
            <tr>
              <td colSpan={columns.length} className="p-0">
                {emptyState}
              </td>
            </tr>
          ) : (
            rows.map((row, rowIndex) => (
              <tr
                key={rowKey(row, rowIndex)}
                onClick={onRowClick ? () => onRowClick(row) : undefined}
                className={cn(
                  "border-b border-border/60 last:border-0 transition-colors",
                  onRowClick && "cursor-pointer hover:bg-accent/50",
                )}
              >
                {columns.map((col, i) => (
                  <td
                    key={i}
                    className={cn(
                      "px-4 py-3",
                      col.numeric && "text-right tabular-nums",
                      col.className,
                    )}
                  >
                    {col.cell(row)}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
