/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // The codebase uses `import type { Route } from "next"` (statically typed links).
  typedRoutes: true,
};

export default nextConfig;
