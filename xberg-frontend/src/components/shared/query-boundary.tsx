"use client";

import * as React from "react";
import { AlertTriangle } from "lucide-react";
import { ApiError } from "@/lib/api/errors";
import { Button } from "@/components/ui/button";
import { EmptyState } from "./empty-state";
import { cn } from "@/lib/utils";

interface QueryBoundaryProps {
  isLoading: boolean;
  isError: boolean;
  error?: unknown;
  /** True when the query succeeded but returned nothing to show. */
  isEmpty?: boolean;
  onRetry?: () => void;
  /** Skeleton to render while loading; falls back to a generic pulse. */
  loadingFallback?: React.ReactNode;
  /** Empty-state override. */
  emptyFallback?: React.ReactNode;
  className?: string;
  children: React.ReactNode;
}

/**
 * Unifies the loading / error / empty / success states around a query so
 * feature components stay focused on the happy path.
 */
export function QueryBoundary({
  isLoading,
  isError,
  error,
  isEmpty,
  onRetry,
  loadingFallback,
  emptyFallback,
  className,
  children,
}: QueryBoundaryProps) {
  if (isLoading) {
    return (
      <div className={className}>
        {loadingFallback ?? (
          <div className="space-y-3">
            <div className="h-24 animate-pulse rounded-lg bg-muted" />
            <div className="h-24 animate-pulse rounded-lg bg-muted" />
          </div>
        )}
      </div>
    );
  }

  if (isError) {
    const message =
      error instanceof ApiError
        ? error.message
        : "We couldn't load this. Please try again.";
    return (
      <div className={cn(className)}>
        <EmptyState
          icon={AlertTriangle}
          title="Something went wrong"
          description={message}
          action={
            onRetry ? (
              <Button variant="outline" size="sm" onClick={onRetry}>
                Try again
              </Button>
            ) : undefined
          }
        />
      </div>
    );
  }

  if (isEmpty) {
    return (
      <div className={className}>
        {emptyFallback ?? (
          <EmptyState
            title="Nothing here yet"
            description="Once there's data, it'll show up here."
          />
        )}
      </div>
    );
  }

  return <div className={className}>{children}</div>;
}
