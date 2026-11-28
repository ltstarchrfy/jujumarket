import type { NextConfig } from "next";
import path from "path";

const isProd = process.env.NODE_ENV === "production";

const nextConfig: NextConfig = {
  ...(isProd ? { output: "standalone" as const } : {}),
  typescript: {
    ignoreBuildErrors: true,
  },
  reactStrictMode: false,
  images: {
    unoptimized: true,
  },
  // Route each page path to the main SPA page (URL routing)
  async rewrites() {
    return [
      { source: "/download", destination: "/" },
      { source: "/Verifikasi", destination: "/" },
      { source: "/Dashboard", destination: "/" },
      { source: "/verif", destination: "/" },
      { source: "/discord", destination: "/" },
      { source: "/tutorial", destination: "/" },
      { source: "/changelog", destination: "/" },
      { source: "/Buyvip", destination: "/" },
      { source: "/qris", destination: "/" },
      { source: "/barbosa", destination: "/" },
    ];
  },
  // Bandwidth saver: long cache for static assets so repeat visitors
  // don't re-download them (Vercel quota is per-account egress)
  async headers() {
    return [
      {
        source: "/:asset(music|flip|click).mp3",
        headers: [
          { key: "Cache-Control", value: "public, max-age=2592000, stale-while-revalidate=86400" },
        ],
      },
      {
        source: "/:asset(vip-popup.jpg|ff-max-image.jpg|ff-original-image.jpg|ff-old-icon.jpg|QRIS.png|avatar.jpg)",
        headers: [
          { key: "Cache-Control", value: "public, max-age=2592000, stale-while-revalidate=86400" },
        ],
      },
      {
        // Service worker must always revalidate so updates are picked up
        source: "/sw.js",
        headers: [{ key: "Cache-Control", value: "no-cache, must-revalidate" }],
      },
    ];
  },
  turbopack: {
    root: path.resolve(__dirname),
    resolveAlias: {
      "firebase/database": "@firebase/database",
    },
  },
  serverExternalPackages: ["firebase/database", "@firebase/database"],
};

export default nextConfig;
