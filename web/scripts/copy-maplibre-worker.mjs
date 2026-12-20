// Salin worker MapLibre ke public/ (bundler Next.js tidak bisa memuatnya dari node_modules).
// Dijalankan otomatis sebelum `dev` dan `build`.
import { copyFileSync, mkdirSync } from "node:fs"
import { dirname, join } from "node:path"
import { createRequire } from "node:module"

const require = createRequire(import.meta.url)
const dist = dirname(require.resolve("maplibre-gl/package.json")) + "/dist"
const out = join(process.cwd(), "public", "maplibre")
mkdirSync(out, { recursive: true })
copyFileSync(join(dist, "maplibre-gl-worker.mjs"), join(out, "maplibre-gl-worker.mjs"))
console.log("worker MapLibre disalin ke public/maplibre/")
