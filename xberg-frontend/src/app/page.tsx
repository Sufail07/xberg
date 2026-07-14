import Link from "next/link";

export default function LandingPage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-8 px-6 text-center">
      <div className="space-y-4">
        <h1 className="text-5xl font-bold tracking-tight sm:text-6xl">Xberg</h1>
        <p className="mx-auto max-w-xl text-lg text-muted-foreground">
          Journal, analytics and backtesting in a single place. Connect your brokers,
          auto-sync trades, and understand your edge.
        </p>
      </div>
      <div className="flex gap-4">
        <Link
          href="/register"
          className="rounded-md bg-primary px-6 py-3 font-medium text-primary-foreground transition hover:opacity-90"
        >
          Get started
        </Link>
        <Link
          href="/login"
          className="rounded-md border border-border px-6 py-3 font-medium transition hover:bg-accent"
        >
          Sign in
        </Link>
      </div>
    </main>
  );
}
