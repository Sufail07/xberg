import { NextResponse, type NextRequest } from "next/server";
import { ACCESS_COOKIE, REFRESH_COOKIE } from "@/lib/auth/cookies";

/**
 * Route guard for the dashboard. Presence of either session cookie is enough to
 * pass — the BFF refreshes an expired access token on the first data call. When
 * neither cookie exists, redirect to /login with a `next` param for return.
 *
 * Note: cookies are httpOnly, so this presence check is the correct signal;
 * middleware can read them even though the browser's JS cannot.
 */
const PROTECTED_PREFIXES = [
  "/dashboard",
  "/accounts",
  "/trades",
  "/journal",
  "/analytics",
  "/calendar",
  "/import",
  "/broker-sync",
  "/strategies",
  "/backtesting",
  "/reports",
  "/communities",
  "/ai",
  "/notifications",
  "/subscription",
  "/admin",
  "/settings",
];

const AUTH_ROUTES = ["/login", "/register", "/forgot-password", "/reset-password"];

export function middleware(req: NextRequest) {
  const { pathname } = req.nextUrl;
  const hasSession = Boolean(
    req.cookies.get(ACCESS_COOKIE)?.value ||
      req.cookies.get(REFRESH_COOKIE)?.value,
  );

  const isProtected = PROTECTED_PREFIXES.some(
    (p) => pathname === p || pathname.startsWith(`${p}/`),
  );
  const isAuthRoute = AUTH_ROUTES.some((p) => pathname.startsWith(p));

  if (isProtected && !hasSession) {
    const url = req.nextUrl.clone();
    url.pathname = "/login";
    url.searchParams.set("next", pathname);
    return NextResponse.redirect(url);
  }

  // Signed-in users shouldn't sit on auth screens.
  if (isAuthRoute && hasSession) {
    const url = req.nextUrl.clone();
    url.pathname = "/dashboard";
    url.search = "";
    return NextResponse.redirect(url);
  }

  return NextResponse.next();
}

export const config = {
  // Run on everything except Next internals, API routes, and static assets.
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico|.*\\..*).*)"],
};
