// Konfigurasi Cloudflare untuk demo v2 (ADR 0010). Deploy: lihat deploy/README.md.
import { bindings, defineConfig, defineContainer, exports } from "cf/config"
import * as entrypoint from "./src/index.ts" with { type: "cf-worker" }

const WORKER = "locintel"

const api = defineContainer({
  name: "locintel-api",
  schedulingPolicy: "durable-object",
  // Image dibangun dari akar repo: api/, modul skor pipeline, dan snapshots/.
  images: { api: { dockerfile: "../Dockerfile", buildContext: ".." } },
})

export default defineConfig({
  worker: {
    name: WORKER,
    entrypoint,
    compatibilityDate: "2026-12-19",
    assets: { runWorkerFirst: ["/api/*"], htmlHandling: "force-trailing-slash", notFoundHandling: "404-page" },
    observability: { enabled: true },
    env: {
      API: bindings.durableObject({ worker: WORKER, exportName: "ApiContainer" }),
    },
    exports: {
      ApiContainer: exports.durableObject({ storage: "sqlite", container: api }),
    },
  },
  containers: [api],
})
