import type { ReactNode } from "react";
import { Shell } from "@/components/layout";

/**
 * Protected application layout. Route access is enforced by middleware; the
 * signed-in user (for the topbar) will be hydrated from the BFF `/api/auth/me`
 * endpoint once the auth plumbing lands in the next slice.
 */
export default function DashboardLayout({
  children,
}: {
  children: ReactNode;
}) {
  return <Shell>{children}</Shell>;
}
