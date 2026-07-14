import { Sparkles } from "lucide-react";
import { PageHeader } from "./page-header";
import { EmptyState } from "./empty-state";
import { Badge } from "@/components/ui/badge";

interface ComingSoonProps {
  title: string;
  description?: string;
}

/**
 * Polished placeholder for modules whose backend isn't live yet. Rendered by
 * gated routes so the nav stays complete without inventing contracts.
 */
export function ComingSoon({ title, description }: ComingSoonProps) {
  return (
    <div>
      <PageHeader
        title={title}
        description={description}
        actions={<Badge variant="marker">Soon</Badge>}
      />
      <EmptyState
        icon={Sparkles}
        title={`${title} is coming soon`}
        description="This module is on the roadmap. It'll light up here the moment its backend ships — no action needed."
      />
    </div>
  );
}
