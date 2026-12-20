"use client"

import { useMutation, useQuery } from "@tanstack/react-query"
import Link from "next/link"
import { usePathname, useRouter, useSearchParams } from "next/navigation"
import { useCallback, useMemo, useState } from "react"
import { api, type City } from "@/lib/api"
import { LABEL_STYLE } from "@/lib/format"
import { BranchForm } from "./BranchForm"
import { Legend } from "./Legend"
import { MapView, type MapMarker } from "./MapView"
import { ScorePanel } from "./ScorePanel"

type Mode = "titik" | "panas" | "cabang"

const MODES: { id: Mode; label: string; hint: string }[] = [
  { id: "titik", label: "Analisis titik", hint: "Klik peta untuk menilai satu titik." },
  { id: "panas", label: "Peta panas", hint: "Warna menunjukkan skor tiap area. Perbesar peta untuk sel yang lebih kecil." },
  { id: "cabang", label: "Multi-cabang", hint: "Cari beberapa lokasi yang saling berjauhan dan tidak berebut pasar." },
]

export function Explorer() {
  const cities = useQuery({ queryKey: ["cities"], queryFn: api.cities })

  if (cities.isPending) return <FullMessage text="Memuat data kota…" />
  if (cities.isError) return <FullMessage text={cities.error.message} error />
  if (!cities.data.length) return <FullMessage text="Belum ada kota yang dimuat ke database." error />
  return <CityExplorer cities={cities.data} />
}

function FullMessage({ text, error }: { text: string; error?: boolean }) {
  return (
    <div className="flex h-dvh items-center justify-center p-6">
      <p className={error ? "text-red-700" : "text-stone-600"}>{text}</p>
    </div>
  )
}

function CityExplorer({ cities }: { cities: City[] }) {
  const router = useRouter()
  const pathname = usePathname()
  const params = useSearchParams()

  const city = cities.find((c) => c.slug === params.get("kota")) ?? cities[0]
  const category = city.kategori.find((k) => k.slug === params.get("kategori")) ?? city.kategori[0]
  const mode = (MODES.find((m) => m.id === params.get("mode"))?.id ?? "titik") as Mode
  const lat = Number(params.get("lat"))
  const lon = Number(params.get("lon"))
  const point = params.get("lat") && params.get("lon") && !isNaN(lat) && !isNaN(lon) ? { lat, lon } : null

  const setParams = useCallback(
    (patch: Record<string, string | null>) => {
      const next = new URLSearchParams(params.toString())
      for (const [k, v] of Object.entries(patch)) {
        if (v == null) next.delete(k)
        else next.set(k, v)
      }
      router.replace(`${pathname}?${next.toString()}`, { scroll: false })
    },
    [params, pathname, router],
  )

  const [flyTo, setFlyTo] = useState<{ lat: number; lon: number; zoom?: number; key: number } | null>(null)
  const fly = (lat: number, lon: number, zoom?: number) => setFlyTo({ lat, lon, zoom, key: Date.now() })

  const sources = useQuery({ queryKey: ["sources", city.slug], queryFn: () => api.sources(city.slug) })
  const heat8 = useQuery({
    queryKey: ["heat", city.slug, category.slug, city.display_res],
    queryFn: () => api.heatmap(city.slug, category.slug, city.display_res),
  })
  const heat9 = useQuery({
    queryKey: ["heat", city.slug, category.slug, city.h3_res],
    queryFn: () => api.heatmap(city.slug, category.slug, city.h3_res),
  })
  const score = useQuery({
    queryKey: ["score", city.slug, category.slug, point?.lat, point?.lon],
    queryFn: () => api.score(city.slug, category.slug, point!.lat, point!.lon),
    enabled: mode === "titik" && point != null,
    retry: false,
  })
  const top = useQuery({
    queryKey: ["top", city.slug, category.slug],
    queryFn: () => api.topAreas(city.slug, category.slug, 10),
    enabled: mode === "panas",
  })
  const branches = useMutation({
    mutationKey: ["branches", city.slug, category.slug],
    mutationFn: ({ n, km }: { n: number; km: number }) => api.multiBranch(city.slug, category.slug, n, km),
  })

  const attribution = useMemo(
    () => (sources.data ? "Data: " + sources.data.sumber.map((s) => s.nama).join(" · ") : ""),
    [sources.data],
  )

  const markers: MapMarker[] = useMemo(() => {
    if (mode === "cabang" && branches.data)
      return branches.data.cabang.map((b, i) => ({ id: b.h3, lat: b.lat, lon: b.lon, text: String(i + 1) }))
    if (mode === "panas" && top.data)
      return top.data.area.map((a) => ({ id: a.h3, lat: a.lat, lon: a.lon, text: String(a.peringkat) }))
    return []
  }, [mode, branches.data, top.data])

  const showScore = mode === "titik" && score.data

  return (
    <div className="flex h-dvh flex-col md:flex-row">
      <aside className="order-2 flex min-h-0 w-full flex-1 flex-col border-t border-stone-200 bg-white md:order-1 md:w-[400px] md:flex-none md:border-r md:border-t-0">
        <header className="border-b border-stone-200 p-4">
          <div className="flex items-baseline justify-between">
            <h1 className="text-lg font-semibold text-stone-900">Prospek Lokasi · {city.nama}</h1>
            <Link href="/tentang" className="text-sm text-blue-700 hover:underline">
              Tentang
            </Link>
          </div>
          <label className="mt-3 block text-sm text-stone-700">
            Jenis usaha
            <select
              value={category.slug}
              onChange={(e) => {
                branches.reset()
                setParams({ kategori: e.target.value })
              }}
              className="mt-1 w-full rounded-md border border-stone-300 bg-white px-2 py-1.5"
            >
              {city.kategori.map((k) => (
                <option key={k.slug} value={k.slug}>
                  {k.label}
                  {k.kelengkapan_data === "diduga_kurang" ? " (data diduga kurang)" : ""}
                </option>
              ))}
            </select>
          </label>
          <div className="mt-3 grid grid-cols-3 gap-1 rounded-lg bg-stone-100 p-1" role="tablist">
            {MODES.map((m) => (
              <button
                key={m.id}
                role="tab"
                aria-selected={mode === m.id}
                onClick={() => setParams({ mode: m.id })}
                className={`rounded-md px-2 py-1.5 text-sm ${
                  mode === m.id ? "bg-white font-medium text-stone-900 shadow-sm" : "text-stone-600 hover:text-stone-900"
                }`}
              >
                {m.label}
              </button>
            ))}
          </div>
        </header>

        <div className="flex-1 overflow-y-auto p-4">
          <p className="mb-4 text-sm text-stone-600">{MODES.find((m) => m.id === mode)!.hint}</p>
          {category.kelengkapan_data === "diduga_kurang" && (
            <p className="mb-4 rounded-lg border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900">
              Jumlah {category.label.toLowerCase()} di sumber data diduga kurang dari kenyataan. Skor untuk kategori
              ini adalah gambaran kasar.
            </p>
          )}

          {mode === "titik" && (
            <>
              {!point && <p className="text-sm text-stone-500">Belum ada titik yang dipilih.</p>}
              {point && score.isPending && <p className="text-sm text-stone-500">Menghitung…</p>}
              {point && score.isError && <p className="text-sm text-red-700">{score.error.message}</p>}
              {showScore && <ScorePanel result={score.data} categoryLabel={category.label} />}
            </>
          )}

          {mode === "panas" && (
            <div className="space-y-5">
              <Legend low={city.label_skor.rendah_di_bawah} high={city.label_skor.tinggi_mulai} />
              <section>
                <h3 className="mb-2 text-sm font-semibold text-stone-800">Area teratas</h3>
                {top.isPending && <p className="text-sm text-stone-500">Memuat…</p>}
                {top.isError && <p className="text-sm text-red-700">{top.error.message}</p>}
                <ol className="space-y-1" data-testid="top-areas">
                  {top.data?.area.map((a) => (
                    <li key={a.h3}>
                      <button
                        onClick={() => fly(a.lat, a.lon)}
                        className="flex w-full items-center gap-3 rounded-md px-2 py-1.5 text-left text-sm hover:bg-stone-50"
                      >
                        <span className="w-5 text-right tabular-nums text-stone-500">{a.peringkat}</span>
                        <span className="flex-1 truncate text-stone-800">{a.desa ?? a.kecamatan ?? "Tanpa nama"}</span>
                        <span className={`rounded-full px-2 text-xs ${LABEL_STYLE[a.label]}`}>{a.skor}</span>
                      </button>
                    </li>
                  ))}
                </ol>
                <p className="mt-2 text-xs text-stone-500">
                  Area yang berdekatan digabung supaya daftar tidak berisi tetangga yang sama.
                </p>
              </section>
              <button
                onClick={() => {
                  if (top.data?.area[0]) {
                    const a = top.data.area[0]
                    setParams({ mode: "titik", lat: a.lat.toFixed(6), lon: a.lon.toFixed(6) })
                  }
                }}
                className="text-sm text-blue-700 hover:underline"
                disabled={!top.data?.area.length}
              >
                Lihat rincian area teratas →
              </button>
            </div>
          )}

          {mode === "cabang" && (
            <>
              <BranchForm
                pending={branches.isPending}
                result={branches.data}
                onSubmit={(n, km) => branches.mutate({ n, km })}
                onPick={(lat, lon) => fly(lat, lon)}
              />
              {branches.isError && <p className="mt-3 text-sm text-red-700">{branches.error.message}</p>}
            </>
          )}
        </div>
      </aside>

      <main className="relative order-1 h-[45dvh] shrink-0 md:order-2 md:h-auto md:flex-1">
        <MapView
          bbox={city.bbox}
          attribution={attribution}
          heat8={heat8.data}
          heat9={heat9.data}
          heatOpacity={mode === "panas" ? 0.65 : 0.25}
          hoverHeat={mode === "panas"}
          catchment={showScore ? score.data.area_tangkapan.geometri : null}
          points={showScore ? score.data.kompetitor_terdekat : []}
          selected={mode === "titik" ? point : null}
          markers={markers}
          flyTo={flyTo}
          onClick={
            mode === "titik"
              ? (la, lo) => setParams({ lat: la.toFixed(6), lon: lo.toFixed(6) })
              : undefined
          }
        />
        {(heat8.isError || heat9.isError) && (
          <p className="absolute left-3 top-3 rounded bg-white/90 px-2 py-1 text-sm text-red-700 shadow">
            Peta panas gagal dimuat.
          </p>
        )}
      </main>
    </div>
  )
}
