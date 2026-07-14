"use client";

import { useMemo } from "react";
import { Loader2 } from "lucide-react";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { cn } from "@/lib/utils";
import { CANONICAL_LABELS, REQUIRED_FIELDS, type CanonicalField } from "../types";

interface MappingEditorProps {
  /** Detected CSV headers (the keys of `mapping`). */
  headers: string[];
  /** Current header → canonical-field mapping. Unmapped headers may be absent. */
  mapping: Record<string, string>;
  /** Canonical fields a header can map to. */
  fields: readonly CanonicalField[];
  /** Emit the full next mapping when any single row changes. */
  onChange: (mapping: Record<string, string>) => void;
  /** Disable inputs while an update is in flight. */
  busy?: boolean;
}

const UNMAPPED = "";

/**
 * Per-header dropdowns that assign each CSV column to a canonical field (or
 * leave it unmapped). Prevents double-assigning a field: an option is disabled
 * where it's already claimed by another header. Emits the complete next mapping
 * so the parent can round-trip it to the backend for re-validation.
 */
export function MappingEditor({
  headers,
  mapping,
  fields,
  onChange,
  busy,
}: MappingEditorProps) {
  // field -> header currently claiming it (for conflict detection).
  const claimedBy = useMemo(() => {
    const out: Record<string, string> = {};
    for (const [header, field] of Object.entries(mapping)) {
      if (field) out[field] = header;
    }
    return out;
  }, [mapping]);

  function setHeaderField(header: string, field: string) {
    const next: Record<string, string> = { ...mapping };
    if (field === UNMAPPED) {
      delete next[header];
    } else {
      // Releasing the field from any other header keeps the mapping 1:1.
      for (const h of Object.keys(next)) {
        if (next[h] === field) delete next[h];
      }
      next[header] = field;
    }
    onChange(next);
  }

  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {headers.map((header) => {
        const current = mapping[header] ?? UNMAPPED;
        const options = [
          { value: UNMAPPED, label: "— Ignore column —" },
          ...fields.map((f) => {
            const takenBy = claimedBy[f];
            const takenElsewhere = takenBy != null && takenBy !== header;
            return {
              value: f,
              label:
                CANONICAL_LABELS[f] +
                (REQUIRED_FIELDS.includes(f) ? " *" : "") +
                (takenElsewhere ? ` (→ ${takenBy})` : ""),
            };
          }),
        ];

        return (
          <div key={header} className="space-y-1.5">
            <Label
              htmlFor={`map-${header}`}
              className={cn("truncate", current === UNMAPPED && "text-muted-foreground")}
              title={header}
            >
              {header}
            </Label>
            <Select
              id={`map-${header}`}
              options={options}
              value={current}
              disabled={busy}
              onChange={(e) => setHeaderField(header, e.target.value)}
            />
          </div>
        );
      })}

      {busy && (
        <div className="col-span-full flex items-center gap-2 text-xs text-muted-foreground">
          <Loader2 className="h-3.5 w-3.5 animate-spin" /> Re-validating…
        </div>
      )}
    </div>
  );
}
