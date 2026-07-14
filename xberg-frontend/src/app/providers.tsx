"use client";

import * as React from "react";
import { QueryClientProvider } from "@tanstack/react-query";
import { ReactQueryDevtools } from "@tanstack/react-query-devtools";
import { ThemeProvider } from "next-themes";
import { getQueryClient } from "@/lib/query";
import { Toaster } from "@/components/ui/toaster";

/**
 * App-wide client providers. Dark is locked as the default and only theme for
 * now (`forcedTheme`), matching the soft-black product design; the ThemeProvider
 * stays in place so a light toggle can be enabled later without re-plumbing.
 */
export function Providers({ children }: { children: React.ReactNode }) {
  // Stable client across renders (per browser session).
  const [queryClient] = React.useState(getQueryClient);

  return (
    <ThemeProvider
      attribute="class"
      defaultTheme="dark"
      forcedTheme="dark"
      enableSystem={false}
      disableTransitionOnChange
    >
      <QueryClientProvider client={queryClient}>
        {children}
        <Toaster />
        {process.env.NODE_ENV === "development" && (
          <ReactQueryDevtools initialIsOpen={false} />
        )}
      </QueryClientProvider>
    </ThemeProvider>
  );
}
