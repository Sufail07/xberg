"use client";

import { useRef, useState } from "react";
import Image from "next/image";
import { ImagePlus, Loader2, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { uploadScreenshot } from "../api";
import type { Screenshot } from "../types";

/**
 * Screenshot manager: uploads via presigned PUT (direct to storage) and tracks
 * object keys. Existing screenshots arrive with a presigned GET `url`; freshly
 * uploaded ones only have a key until the journal is saved and re-read.
 */
export function ScreenshotUploader({
  tradeId,
  existing,
  keys,
  onChange,
}: {
  tradeId: string;
  existing: Screenshot[];
  keys: string[];
  onChange: (keys: string[]) => void;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const urlByKey = new Map(existing.map((s) => [s.key, s.url]));

  async function onFiles(files: FileList | null) {
    if (!files?.length) return;
    setError(null);
    setUploading(true);
    try {
      const uploaded: string[] = [];
      for (const file of Array.from(files)) {
        uploaded.push(await uploadScreenshot(tradeId, file));
      }
      onChange([...keys, ...uploaded]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap gap-2">
        {keys.map((key) => {
          const url = urlByKey.get(key);
          return (
            <div
              key={key}
              className="group relative h-16 w-16 overflow-hidden rounded-md border border-border bg-muted"
            >
              {url ? (
                <Image src={url} alt="Screenshot" fill className="object-cover" unoptimized />
              ) : (
                <div className="flex h-full items-center justify-center text-[10px] text-muted-foreground">
                  pending
                </div>
              )}
              <button
                type="button"
                aria-label="Remove screenshot"
                onClick={() => onChange(keys.filter((k) => k !== key))}
                className="absolute right-0.5 top-0.5 rounded bg-background/80 p-0.5 opacity-0 transition-opacity group-hover:opacity-100"
              >
                <X className="h-3 w-3" />
              </button>
            </div>
          );
        })}

        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          disabled={uploading}
          className="flex h-16 w-16 flex-col items-center justify-center gap-1 rounded-md border border-dashed border-border text-muted-foreground transition-colors hover:text-foreground disabled:opacity-50"
        >
          {uploading ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <ImagePlus className="h-4 w-4" />
          )}
        </button>
      </div>

      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        multiple
        hidden
        onChange={(e) => onFiles(e.target.files)}
      />
      {error && <p className="text-xs text-destructive">{error}</p>}
      <Button
        type="button"
        variant="ghost"
        size="sm"
        onClick={() => inputRef.current?.click()}
        disabled={uploading}
      >
        <ImagePlus className="h-4 w-4" />
        Add screenshot
      </Button>
    </div>
  );
}
