// Worker demo v2 (ADR 0010, spec §5.12).
// - Permintaan selain /api/* dilayani Workers Static Assets (ekspor statis web/out).
// - /api/* diteruskan ke satu Container yang menjalankan FastAPI (api/), dengan IP pengunjung di X-Forwarded-For.
import { DurableObject } from "cloudflare:workers"

const PORT = 8000
// Container tidur setelah 10 menit tanpa permintaan; permintaan berikutnya menunggu container bangun.
const INACTIVITY_TIMEOUT_MS = 10 * 60 * 1000

interface Env {
  API: DurableObjectNamespace<ApiContainer>
}

export class ApiContainer extends DurableObject<Env> {
  private starting: Promise<void> | undefined
  private monitoring: Promise<void> | undefined

  constructor(ctx: DurableObjectState, env: Env) {
    super(ctx, env)
    const container = ctx.container
    if (container?.running) {
      void ctx.blockConcurrencyWhile(() => container.setInactivityTimeout(INACTIVITY_TIMEOUT_MS))
      this.observeExit()
    }
  }

  async fetch(request: Request): Promise<Response> {
    this.starting ??= this.startAndWaitForPort().finally(() => {
      this.starting = undefined
    })
    await this.starting

    const url = new URL(request.url)
    url.protocol = "http:"
    url.host = "container"
    const forwarded = new Request(url, request)
    forwarded.headers.delete("host")
    return this.ctx.container!.getTcpPort(PORT).fetch(forwarded)
  }

  private async startAndWaitForPort(): Promise<void> {
    const container = this.ctx.container!
    if (!container.running) {
      container.start({ image: container.images.api, instance: "basic", enableInternet: false })
    }
    this.observeExit()
    await container.setInactivityTimeout(INACTIVITY_TIMEOUT_MS)

    // running berarti container diminta jalan, belum tentu server HTTP-nya siap.
    const port = container.getTcpPort(PORT)
    for (let attempt = 0; attempt < 150; attempt++) {
      try {
        const res = await port.fetch("http://container/api/v1/health", { signal: AbortSignal.timeout(1000) })
        await res.body?.cancel()
        if (res.ok) return
      } catch {
        // Port belum mendengarkan; coba lagi.
      }
      await scheduler.wait(200)
    }
    throw new Error(`Container API tidak siap di port ${PORT}`)
  }

  private observeExit(): void {
    if (this.monitoring) return
    this.monitoring = this.ctx
      .container!.monitor()
      .then(() => console.log("Container API berhenti"))
      .catch((error: unknown) => console.error("Container API gagal:", error))
      .finally(() => {
        this.monitoring = undefined
      })
    this.ctx.waitUntil(this.monitoring)
  }
}

export default {
  async fetch(request, env): Promise<Response> {
    // Hanya /api/* yang sampai ke sini (assets.runWorkerFirst); sisanya dilayani Static Assets.
    const headers = new Headers(request.headers)
    headers.set("X-Forwarded-For", request.headers.get("CF-Connecting-IP") ?? "unknown")
    try {
      return await env.API.getByName("api").fetch(new Request(request, { headers }))
    } catch (error) {
      console.error(error)
      return Response.json(
        { detail: "Server analisis sedang disiapkan atau bermasalah. Coba lagi dalam beberapa detik." },
        { status: 503, headers: { "Retry-After": "5" } },
      )
    }
  },
} satisfies ExportedHandler<Env>
