import type { NextConfig } from "next";

const backend = (process.env.FINMATE_API_URL || "http://127.0.0.1:5000").replace(/\/$/, "");
const config: NextConfig = {
  poweredByHeader: false,
  devIndicators: false,
  async rewrites() {
    return [{ source: "/api/:path*", destination: backend + "/api/:path*" }];
  },
};
export default config;

