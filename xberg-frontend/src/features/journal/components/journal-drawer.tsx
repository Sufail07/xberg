"use client";

import { useEffect, useState } from "react";
import { ExternalLink } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { Skeleton } from "@/components/ui/skeleton";
import { ApiError } from "@/lib/api/errors";
import { AuthError } from "@/features/auth/components/auth-error";
import { useJournal, useSetTradeTags, useTradeTags, useUpsertJournal } from "../hooks";
import { EMOTIONS, MARKET_CONDITIONS, type Confluence } from "../types";
import { RatingInput } from "./rating-input";
import { TagPicker } from "./tag-picker";
import { ScreenshotUploader } from "./screenshot-uploader";

const emotionOptions = [
  { value: "", label: "—" },
  ...EMOTIONS.map((e) => ({ value: e, label: e[0]!.toUpperCase() + e.slice(1) })),
];
const conditionOptions = [
  { value: "", label: "—" },
  ...MARKET_CONDITIONS.map((c) => ({ value: c, label: c[0]!.toUpperCase() + c.slice(1) })),
];

interface DraftState {
  notes: string;
  emotion: string;
  market_condition: string;
  rating: number | null;
  tradingview_url: string;
  confluences: Confluence[];
  screenshotKeys: string[];
}

const EMPTY_DRAFT: DraftState = {
  notes: "",
  emotion: "",
  market_condition: "",
  rating: null,
  tradingview_url: "",
  confluences: [],
  screenshotKeys: [],
};

export function JournalDrawer({
  tradeId,
  open,
  onOpenChange,
}: {
  tradeId: string | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const journal = useJournal(open ? tradeId : null);
  const tradeTags = useTradeTags(open ? tradeId : null);
  const upsert = useUpsertJournal(tradeId ?? "");
  const setTags = useSetTradeTags(tradeId ?? "");

  const [draft, setDraft] = useState<DraftState>(EMPTY_DRAFT);
  const [selectedTags, setSelectedTags] = useState<Set<string>>(new Set());
  const [newConfluence, setNewConfluence] = useState("");

  // Hydrate the draft when the journal entry loads (or resets to empty on 404).
  useEffect(() => {
    if (!open) return;
    const j = journal.data;
    setDraft({
      notes: j?.notes ?? "",
      emotion: j?.emotion ?? "",
      market_condition: j?.market_condition ?? "",
      rating: j?.rating ?? null,
      tradingview_url: j?.tradingview_url ?? "",
      confluences: j?.confluences_met ?? [],
      screenshotKeys: j?.screenshots.map((s) => s.key) ?? [],
    });
  }, [open, journal.data]);

  useEffect(() => {
    if (open && tradeTags.data) {
      setSelectedTags(new Set(tradeTags.data.map((t) => t.id)));
    }
  }, [open, tradeTags.data]);

  function set<K extends keyof DraftState>(key: K, value: DraftState[K]) {
    setDraft((d) => ({ ...d, [key]: value }));
  }

  function toggleTag(id: string) {
    setSelectedTags((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function addConfluence() {
    const key = newConfluence.trim();
    if (!key) return;
    if (!draft.confluences.some((c) => c.key === key)) {
      set("confluences", [...draft.confluences, { key, met: true }]);
    }
    setNewConfluence("");
  }

  async function onSave() {
    if (!tradeId) return;
    try {
      await upsert.mutateAsync({
        notes: draft.notes || undefined,
        emotion: draft.emotion || undefined,
        market_condition: draft.market_condition || undefined,
        rating: draft.rating,
        tradingview_url: draft.tradingview_url || undefined,
        confluences_met: draft.confluences,
        screenshot_keys: draft.screenshotKeys,
      });
      // Persist tag set alongside the journal entry.
      await setTags.mutateAsync([...selectedTags]);
      onOpenChange(false);
    } catch {
      // surfaced below
    }
  }

  const loading = journal.isLoading && !journal.data;
  // A 404 (no entry yet) is expected, not an error to surface.
  const loadError =
    journal.error instanceof ApiError && journal.error.status !== 404
      ? journal.error.message
      : upsert.error instanceof ApiError
        ? upsert.error.message
        : undefined;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[92vh] overflow-y-auto sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>Trade journal</DialogTitle>
          <DialogDescription>
            Notes, psychology, confluences and screenshots for this trade.
          </DialogDescription>
        </DialogHeader>

        {loading ? (
          <div className="space-y-3">
            <Skeleton className="h-24 w-full" />
            <Skeleton className="h-9 w-full" />
            <Skeleton className="h-9 w-full" />
          </div>
        ) : (
          <div className="space-y-5">
            <AuthError message={loadError} />

            <div className="space-y-1.5">
              <Label htmlFor="notes">Notes</Label>
              <Textarea
                id="notes"
                rows={4}
                placeholder="What was the thesis? How did you execute? What would you change?"
                value={draft.notes}
                onChange={(e) => set("notes", e.target.value)}
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <Label htmlFor="emotion">Emotion</Label>
                <Select
                  id="emotion"
                  options={emotionOptions}
                  value={draft.emotion}
                  onChange={(e) => set("emotion", e.target.value)}
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="market_condition">Market condition</Label>
                <Select
                  id="market_condition"
                  options={conditionOptions}
                  value={draft.market_condition}
                  onChange={(e) => set("market_condition", e.target.value)}
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label>Rating</Label>
              <RatingInput value={draft.rating} onChange={(v) => set("rating", v)} />
            </div>

            <div className="space-y-2">
              <Label>Confluences</Label>
              <div className="flex flex-wrap gap-1.5">
                {draft.confluences.map((c) => (
                  <button
                    key={c.key}
                    type="button"
                    onClick={() =>
                      set(
                        "confluences",
                        draft.confluences.map((x) =>
                          x.key === c.key ? { ...x, met: !x.met } : x,
                        ),
                      )
                    }
                    className={
                      "inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs transition-colors " +
                      (c.met
                        ? "border-transparent bg-profit/15 text-profit"
                        : "border-border text-muted-foreground line-through")
                    }
                  >
                    {c.key}
                  </button>
                ))}
              </div>
              <div className="flex gap-2">
                <Input
                  placeholder="Add a confluence…"
                  value={newConfluence}
                  onChange={(e) => setNewConfluence(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      addConfluence();
                    }
                  }}
                />
                <Button type="button" variant="outline" onClick={addConfluence}>
                  Add
                </Button>
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="tradingview_url">TradingView URL</Label>
              <div className="flex gap-2">
                <Input
                  id="tradingview_url"
                  placeholder="https://www.tradingview.com/x/…"
                  value={draft.tradingview_url}
                  onChange={(e) => set("tradingview_url", e.target.value)}
                />
                {draft.tradingview_url && (
                  <Button asChild variant="outline" size="icon" aria-label="Open chart">
                    <a href={draft.tradingview_url} target="_blank" rel="noreferrer">
                      <ExternalLink className="h-4 w-4" />
                    </a>
                  </Button>
                )}
              </div>
            </div>

            <div className="space-y-1.5">
              <Label>Screenshots</Label>
              {tradeId && (
                <ScreenshotUploader
                  tradeId={tradeId}
                  existing={journal.data?.screenshots ?? []}
                  keys={draft.screenshotKeys}
                  onChange={(keys) => set("screenshotKeys", keys)}
                />
              )}
            </div>

            <div className="space-y-1.5">
              <Label>Tags</Label>
              <TagPicker selected={selectedTags} onToggle={toggleTag} />
            </div>
          </div>
        )}

        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Cancel
          </Button>
          <Button
            type="button"
            onClick={onSave}
            disabled={loading || upsert.isPending || setTags.isPending}
          >
            {upsert.isPending || setTags.isPending ? "Saving…" : "Save journal"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
