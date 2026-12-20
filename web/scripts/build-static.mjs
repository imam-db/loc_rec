// Ekspor statis untuk Cloudflare (ADR 0010): situs di out/, API dipanggil di domain yang sama (/api/v1).
import { spawnSync } from "node:child_process"

const r = spawnSync("npm", ["run", "build"], {
  stdio: "inherit",
  shell: true,
  env: { ...process.env, STATIC_EXPORT: "1", NEXT_PUBLIC_API_URL: "" },
})
process.exit(r.status ?? 1)
