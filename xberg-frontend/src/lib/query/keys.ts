/**
 * Central query-key registry. Feature hooks derive their keys from here so
 * invalidation stays consistent and typo-free across modules. Keyed to the
 * live backend modules; gated modules are added when their backends land.
 */
export const queryKeys = {
  auth: {
    me: () => ["auth", "me"] as const,
  },
  users: {
    me: () => ["users", "me"] as const,
    sessions: () => ["users", "sessions"] as const,
  },
  tradingAccounts: {
    all: () => ["trading-accounts"] as const,
    list: (params?: unknown) => ["trading-accounts", "list", params] as const,
    detail: (id: string) => ["trading-accounts", "detail", id] as const,
    portfolio: () => ["trading-accounts", "portfolio"] as const,
  },
  trades: {
    all: () => ["trades"] as const,
    list: (params?: unknown) => ["trades", "list", params] as const,
    detail: (id: string) => ["trades", "detail", id] as const,
    stats: (params?: unknown) => ["trades", "stats", params] as const,
  },
  journal: {
    entry: (tradeId: string) => ["journal", tradeId] as const,
    tags: () => ["journal", "tags"] as const,
  },
  analytics: {
    overview: (params?: unknown) => ["analytics", "overview", params] as const,
    equityCurve: (params?: unknown) => ["analytics", "equity-curve", params] as const,
    calendar: (params?: unknown) => ["analytics", "calendar", params] as const,
    heatmap: (params?: unknown) => ["analytics", "heatmap", params] as const,
    byStrategy: (params?: unknown) => ["analytics", "by-strategy", params] as const,
    byInstrument: (params?: unknown) => ["analytics", "by-instrument", params] as const,
  },
  csvImport: {
    templates: () => ["csv-import", "templates"] as const,
    batches: () => ["csv-import", "batches"] as const,
    batch: (id: string) => ["csv-import", "batch", id] as const,
  },
  brokerSync: {
    connections: () => ["broker-sync", "connections"] as const,
    connection: (id: string) => ["broker-sync", "connection", id] as const,
    jobs: (params?: unknown) => ["broker-sync", "jobs", params] as const,
  },
} as const;
