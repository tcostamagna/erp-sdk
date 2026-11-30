import type { NextConfig } from "next";

// El navegador habla solo con Next.js; Next reenvía /api/* a Django.
// Así la cookie de sesión y el token CSRF quedan en el mismo dominio (sin CORS).
const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

const nextConfig: NextConfig = {
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${BACKEND_URL}/api/:path*` }];
  },
};

export default nextConfig;
