import type { Route } from "next";
import type { LucideIcon } from "lucide-react";
import {
  LayoutDashboard,
  Wallet,
  CandlestickChart,
  NotebookPen,
  BarChart3,
  CalendarDays,
  Upload,
  RefreshCw,
  Target,
  FlaskConical,
  Users,
  CreditCard,
  Bell,
  Sparkles,
  FileText,
  Settings,
  ShieldCheck,
} from "lucide-react";

export interface NavItem {
  label: string;
  href: Route;
  icon: LucideIcon;
  /** Gated as a polished "Soon" page until its backend module ships. */
  soon?: boolean;
}

export interface NavSection {
  title: string;
  items: NavItem[];
}

/**
 * Sidebar model. `soon: true` items are live routes that render a ComingSoon
 * state — they stay visible in nav (per product spec) but carry no contract.
 * Live vs. gated tracks the backend exactly (see HANDOFF "Live backend modules").
 */
export const navSections: NavSection[] = [
  {
    title: "Overview",
    items: [
      { label: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
      { label: "Accounts", href: "/accounts", icon: Wallet },
    ],
  },
  {
    title: "Trading",
    items: [
      { label: "Trades", href: "/trades", icon: CandlestickChart },
      { label: "Journal", href: "/journal", icon: NotebookPen },
      { label: "Analytics", href: "/analytics", icon: BarChart3 },
      { label: "Calendar", href: "/calendar", icon: CalendarDays, soon: true },
    ],
  },
  {
    title: "Data",
    items: [
      { label: "Import", href: "/import", icon: Upload },
      { label: "Broker Sync", href: "/broker-sync", icon: RefreshCw },
    ],
  },
  {
    title: "Build",
    items: [
      { label: "Strategies", href: "/strategies", icon: Target, soon: true },
      { label: "Backtesting", href: "/backtesting", icon: FlaskConical, soon: true },
      { label: "Reports", href: "/reports", icon: FileText, soon: true },
    ],
  },
  {
    title: "More",
    items: [
      { label: "Communities", href: "/communities", icon: Users, soon: true },
      { label: "AI", href: "/ai", icon: Sparkles, soon: true },
      { label: "Notifications", href: "/notifications", icon: Bell, soon: true },
      { label: "Subscription", href: "/subscription", icon: CreditCard, soon: true },
      { label: "Admin", href: "/admin", icon: ShieldCheck, soon: true },
      { label: "Settings", href: "/settings", icon: Settings, soon: true },
    ],
  },
];
