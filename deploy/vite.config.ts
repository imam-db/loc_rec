import { cloudflare } from "@cloudflare/vite-plugin"
import { defineConfig } from "vite"

// Aset statis = ekspor statis Next.js (jalankan `npm run build:web` lebih dulu).
export default defineConfig({ publicDir: "../web/out", plugins: [cloudflare()] })
