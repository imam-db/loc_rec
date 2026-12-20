import type { NextConfig } from "next"

// STATIC_EXPORT=1 menghasilkan situs statis di out/ untuk Workers Static Assets (ADR 0010).
// Bangun dengan NEXT_PUBLIC_API_URL="" supaya API dipanggil di domain yang sama (/api/v1).
const config: NextConfig = {
  reactStrictMode: true,
  ...(process.env.STATIC_EXPORT ? { output: "export", trailingSlash: true } : {}),
}

export default config
