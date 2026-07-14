import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Badge } from "@/components/ui/badge";

export default function ImportPage() {
  return (
    <div>
      <PageHeader
        title="CSV Import"
        description="Upload broker CSVs, map columns and commit trades."
        actions={<Badge variant="marker">In progress</Badge>}
      />
      <EmptyState
        title="This module is being wired up"
        description="The backend is live; the interface lands in an upcoming slice."
      />
    </div>
  );
}
