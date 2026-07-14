"use client";

import { useMemo, useState } from "react";
import { CheckCircle2, FileUp, Loader2, UploadCloud } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { PageHeader } from "@/components/shared/page-header";
import { AuthError } from "@/features/auth/components/auth-error";
import { ApiError } from "@/lib/api/errors";
import { cn } from "@/lib/utils";
import { useAccounts } from "@/features/trading-accounts";
import { useCommitBatch, useTemplates, useUpdateMapping, useUploadCsv } from "../hooks";
import {
  CANONICAL_FIELDS,
  CANONICAL_LABELS,
  REQUIRED_FIELDS,
  type BatchPreview,
} from "../types";
import { MappingEditor } from "./mapping-editor";
import { PreviewCounts } from "./preview-counts";
import { RecentBatches } from "./recent-batches";

type Step = "upload" | "preview" | "done";

const STEPS: { key: Step; label: string }[] = [
  { key: "upload", label: "Upload" },
  { key: "preview", label: "Preview & map" },
  { key: "done", label: "Commit" },
];

export function ImportView() {
  const accounts = useAccounts();
  const templates = useTemplates();
  const upload = useUploadCsv();
  const updateMapping = useUpdateMapping();
  const commit = useCommitBatch();

  const [step, setStep] = useState<Step>("upload");
  const [accountId, setAccountId] = useState("");
  const [template, setTemplate] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [batch, setBatch] = useState<BatchPreview | null>(null);
  const [committed, setCommitted] = useState<{ imported: number; duplicates: number; skipped: number } | null>(null);

  const accountOptions = [
    { value: "", label: "Select account…" },
    ...(accounts.data ?? []).map((a) => ({ value: a.id, label: a.name })),
  ];
  const templateOptions = [
    { value: "", label: "Auto-detect" },
    ...(templates.data ?? []).map((t) => ({ value: t.key, label: t.label })),
  ];

  // Which required fields are still unmapped in the current mapping.
  const missingRequired = useMemo(() => {
    if (!batch) return [];
    const mapped = new Set(Object.values(batch.column_mapping));
    return REQUIRED_FIELDS.filter((f) => !mapped.has(f));
  }, [batch]);

  async function onUpload() {
    if (!accountId || !file) return;
    const preview = await upload
      .mutateAsync({ accountId, file, brokerTemplate: template || undefined })
      .catch(() => null);
    if (preview) {
      setBatch(preview);
      setStep("preview");
    }
  }

  async function onMappingChange(mapping: Record<string, string>) {
    if (!batch) return;
    const next = await updateMapping
      .mutateAsync({ batchId: batch.batch_id, columnMapping: mapping })
      .catch(() => null);
    if (next) setBatch(next);
  }

  async function onCommit() {
    if (!batch) return;
    const result = await commit.mutateAsync(batch.batch_id).catch(() => null);
    if (result) {
      setCommitted({
        imported: result.imported,
        duplicates: result.duplicates,
        skipped: result.skipped_invalid,
      });
      setStep("done");
    }
  }

  function reset() {
    setStep("upload");
    setAccountId("");
    setTemplate("");
    setFile(null);
    setBatch(null);
    setCommitted(null);
    upload.reset();
    commit.reset();
  }

  const uploadError =
    upload.error instanceof ApiError ? upload.error.message : undefined;
  const commitError =
    commit.error instanceof ApiError ? commit.error.message : undefined;

  return (
    <div className="space-y-6">
      <PageHeader title="Import trades" description="Upload a broker CSV, map columns, and commit." />

      {/* Stepper */}
      <div className="flex items-center gap-2 text-sm">
        {STEPS.map((s, i) => {
          const activeIdx = STEPS.findIndex((x) => x.key === step);
          const done = i < activeIdx;
          const active = i === activeIdx;
          return (
            <div key={s.key} className="flex items-center gap-2">
              <span
                className={cn(
                  "flex h-6 w-6 items-center justify-center rounded-full text-xs",
                  active && "bg-primary text-primary-foreground",
                  done && "bg-secondary text-secondary-foreground",
                  !active && !done && "bg-muted text-muted-foreground",
                )}
              >
                {done ? <CheckCircle2 className="h-4 w-4" /> : i + 1}
              </span>
              <span className={cn(active ? "font-medium" : "text-muted-foreground")}>
                {s.label}
              </span>
              {i < STEPS.length - 1 && <span className="mx-1 h-px w-8 bg-border" />}
            </div>
          );
        })}
      </div>

      {step === "upload" && (
        <Card className="max-w-2xl space-y-4 p-5">
          <AuthError message={uploadError} />
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1.5">
              <Label htmlFor="imp-account">Account</Label>
              <Select
                id="imp-account"
                options={accountOptions}
                value={accountId}
                onChange={(e) => setAccountId(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="imp-template">Broker template</Label>
              <Select
                id="imp-template"
                options={templateOptions}
                value={template}
                onChange={(e) => setTemplate(e.target.value)}
              />
            </div>
          </div>

          <label
            className={cn(
              "flex cursor-pointer flex-col items-center justify-center gap-2 rounded-lg border border-dashed border-border px-6 py-10 text-center transition-colors hover:bg-accent/40",
              file && "border-primary/40 bg-primary/5",
            )}
          >
            <UploadCloud className="h-6 w-6 text-muted-foreground" />
            {file ? (
              <span className="text-sm font-medium">{file.name}</span>
            ) : (
              <>
                <span className="text-sm font-medium">Choose a CSV file</span>
                <span className="text-xs text-muted-foreground">Up to 10 MB, UTF-8</span>
              </>
            )}
            <input
              type="file"
              accept=".csv,text/csv"
              hidden
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            />
          </label>

          <div className="flex justify-end">
            <Button onClick={onUpload} disabled={!accountId || !file || upload.isPending}>
              {upload.isPending ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" /> Uploading…
                </>
              ) : (
                <>
                  <FileUp className="h-4 w-4" /> Upload & preview
                </>
              )}
            </Button>
          </div>
        </Card>
      )}

      {step === "preview" && batch && (
        <div className="space-y-5">
          <PreviewCounts batch={batch} />

          <Card className="p-5">
            <div className="mb-4">
              <h2 className="text-sm font-medium">Column mapping</h2>
              <p className="text-xs text-muted-foreground">
                Map each CSV column to a field. Required: {REQUIRED_FIELDS.map((f) => CANONICAL_LABELS[f]).join(", ")}.
              </p>
            </div>
            <MappingEditor
              headers={batch.detected_headers}
              mapping={batch.column_mapping}
              fields={CANONICAL_FIELDS}
              onChange={onMappingChange}
              busy={updateMapping.isPending}
            />
          </Card>

          <SampleTable batch={batch} />

          <AuthError message={commitError} />
          <div className="flex items-center justify-between">
            <Button variant="ghost" onClick={reset}>
              Start over
            </Button>
            <div className="flex items-center gap-3">
              {missingRequired.length > 0 && (
                <span className="text-xs text-muted-foreground">
                  Map {missingRequired.map((f) => CANONICAL_LABELS[f]).join(", ")} to continue
                </span>
              )}
              <Button
                onClick={onCommit}
                disabled={missingRequired.length > 0 || batch.valid_rows === 0 || commit.isPending}
              >
                {commit.isPending ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" /> Committing…
                  </>
                ) : (
                  `Import ${batch.valid_rows} trades`
                )}
              </Button>
            </div>
          </div>
        </div>
      )}

      {step === "done" && committed && (
        <Card className="max-w-2xl space-y-4 p-6 text-center">
          <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-full bg-profit/15 text-profit">
            <CheckCircle2 className="h-6 w-6" />
          </div>
          <div>
            <h2 className="text-lg font-semibold">Import complete</h2>
            <p className="text-sm text-muted-foreground">
              {committed.imported} imported · {committed.duplicates} duplicates skipped ·{" "}
              {committed.skipped} invalid skipped
            </p>
          </div>
          <div className="flex justify-center gap-2">
            <Button variant="outline" onClick={reset}>
              Import another
            </Button>
          </div>
        </Card>
      )}

      <RecentBatches />
    </div>
  );
}

/** Compact sample-rows table shown during preview. */
function SampleTable({ batch }: { batch: BatchPreview }) {
  const cols = useMemo(() => {
    const set = new Set<string>();
    for (const r of batch.sample) for (const k of Object.keys(r.normalized)) set.add(k);
    return [...set].slice(0, 6);
  }, [batch.sample]);

  if (batch.sample.length === 0) return null;

  return (
    <Card className="overflow-hidden p-0">
      <div className="border-b border-border px-4 py-3 text-sm font-medium">Sample rows</div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border bg-card/60 text-left text-[11px] uppercase tracking-wide text-muted-foreground">
              <th className="px-3 py-2">#</th>
              <th className="px-3 py-2">Status</th>
              {cols.map((c) => (
                <th key={c} className="px-3 py-2">
                  {c}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {batch.sample.slice(0, 8).map((r) => (
              <tr key={r.row_number} className="border-b border-border/60 last:border-0">
                <td className="px-3 py-2 tabular-nums text-muted-foreground">{r.row_number}</td>
                <td className="px-3 py-2">
                  <span
                    className={cn(
                      "text-xs",
                      r.status === "valid" && "text-profit",
                      r.status === "duplicate" && "text-muted-foreground",
                      r.status === "invalid" && "text-loss",
                    )}
                    title={r.error ?? undefined}
                  >
                    {r.status}
                  </span>
                </td>
                {cols.map((c) => (
                  <td key={c} className="whitespace-nowrap px-3 py-2 tabular-nums">
                    {formatCell(r.normalized[c])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

function formatCell(v: unknown): string {
  if (v == null) return "—";
  if (typeof v === "string" || typeof v === "number") return String(v);
  return JSON.stringify(v);
}
