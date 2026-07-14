"use client";

import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import type { CredentialsInput } from "../types";

interface Pair {
  key: string;
  value: string;
}

interface CredentialsFieldsProps {
  /** Called whenever the pairs change, with the assembled record. */
  onChange: (creds: CredentialsInput) => void;
  /** Suggested keys for the chosen platform (prefill blank rows). */
  suggestedKeys?: string[];
  description?: string;
}

/**
 * Free-form key/value editor for broker credentials. Write-only: we never
 * receive existing values back from the API, so this always starts blank and
 * replaces the whole set.
 */
export function CredentialsFields({
  onChange,
  suggestedKeys,
  description,
}: CredentialsFieldsProps) {
  const [pairs, setPairs] = useState<Pair[]>(
    suggestedKeys && suggestedKeys.length
      ? suggestedKeys.map((key) => ({ key, value: "" }))
      : [{ key: "", value: "" }],
  );

  function emit(next: Pair[]) {
    setPairs(next);
    const creds: CredentialsInput = {};
    for (const p of next) {
      const k = p.key.trim();
      if (k && p.value !== "") creds[k] = p.value;
    }
    onChange(creds);
  }

  return (
    <div className="space-y-2">
      <Label>Broker credentials</Label>
      {description && (
        <p className="text-xs text-muted-foreground">{description}</p>
      )}
      <div className="space-y-2">
        {pairs.map((pair, i) => (
          <div key={i} className="flex items-center gap-2">
            <Input
              aria-label="Credential key"
              placeholder="key (e.g. login)"
              value={pair.key}
              onChange={(e) => {
                const next = [...pairs];
                next[i] = { ...next[i]!, key: e.target.value };
                emit(next);
              }}
              className="flex-1"
            />
            <Input
              aria-label="Credential value"
              type="password"
              placeholder="value"
              value={pair.value}
              onChange={(e) => {
                const next = [...pairs];
                next[i] = { ...next[i]!, value: e.target.value };
                emit(next);
              }}
              className="flex-1"
            />
            <Button
              type="button"
              variant="ghost"
              size="icon"
              aria-label="Remove credential"
              onClick={() => emit(pairs.filter((_, idx) => idx !== i))}
              disabled={pairs.length === 1}
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          </div>
        ))}
      </div>
      <Button
        type="button"
        variant="outline"
        size="sm"
        onClick={() => emit([...pairs, { key: "", value: "" }])}
      >
        <Plus className="h-4 w-4" />
        Add field
      </Button>
    </div>
  );
}
