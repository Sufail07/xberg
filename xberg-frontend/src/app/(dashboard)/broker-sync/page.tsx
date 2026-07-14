import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Badge } from "@/components/ui/badge";

export default function BrokerSyncPage() {
  return (
    <div>
      <PageHeader
        title="Broker Sync"
        description="Automatic trade sync and connection health."
        actions={<Badge variant="marker">In progress</Badge>}
      />
      <EmptyState
        title="This module is being wired up"
        description="The backend is live; the interface lands in an upcoming slice."
      />
    </div>
  );
}
