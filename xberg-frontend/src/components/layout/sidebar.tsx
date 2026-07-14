"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { navSections } from "@/config/nav";
import { SoonBadge } from "@/components/shared/soon-badge";
import { cn } from "@/lib/utils";

/** Brand mark — simple monochrome glyph to match the reference. */
function Brand() {
  return (
    <Link href="/dashboard" className="flex items-center gap-2 px-2 py-1">
      <span className="flex h-7 w-7 items-center justify-center rounded-md bg-foreground text-background">
        <span className="text-sm font-bold">X</span>
      </span>
      <span className="text-sm font-semibold tracking-tight">Xberg</span>
    </Link>
  );
}

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="hidden w-60 shrink-0 flex-col border-r border-border bg-card/40 lg:flex">
      <div className="flex h-14 items-center border-b border-border px-3">
        <Brand />
      </div>
      <nav className="flex-1 space-y-6 overflow-y-auto px-3 py-4">
        {navSections.map((section) => (
          <div key={section.title} className="space-y-1">
            <p className="px-2 text-[10px] font-medium uppercase tracking-wider text-muted-foreground/70">
              {section.title}
            </p>
            {section.items.map((item) => {
              const active =
                pathname === item.href || pathname.startsWith(`${item.href}/`);
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "group flex items-center gap-2.5 rounded-md px-2 py-1.5 text-sm transition-colors",
                    active
                      ? "bg-accent text-accent-foreground"
                      : "text-muted-foreground hover:bg-accent/50 hover:text-foreground",
                  )}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span className="flex-1 truncate">{item.label}</span>
                  {item.soon && <SoonBadge />}
                </Link>
              );
            })}
          </div>
        ))}
      </nav>
    </aside>
  );
}
