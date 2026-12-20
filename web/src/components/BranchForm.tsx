"use client"

import { useState } from "react"
import type { MultiBranchResult } from "@/lib/api"
import { LABEL_STYLE, fmt, fmtInt } from "@/lib/format"

interface Props {
  onSubmit: (n: number, minKm: number) => void
  pending: boolean
  result?: MultiBranchResult
  onPick: (lat: number, lon: number) => void
}

export function BranchForm({ onSubmit, pending, result, onPick }: Props) {
  const [n, setN] = useState(5)
  const [km, setKm] = useState(1.5)
  return (
    <div className="space-y-4">
      <form
        className="grid grid-cols-2 gap-3"
        onSubmit={(e) => {
          e.preventDefault()
          onSubmit(n, km)
        }}
      >
        <label className="text-sm text-stone-700">
          Jumlah cabang
          <input
            type="number"
            min={1}
            max={10}
            value={n}
            onChange={(e) => setN(Number(e.target.value))}
            className="mt-1 w-full rounded-md border border-stone-300 px-2 py-1.5"
          />
        </label>
        <label className="text-sm text-stone-700">
          Jarak minimum (km)
          <input
            type="number"
            min={0}
            max={10}
            step={0.1}
            value={km}
            onChange={(e) => setKm(Number(e.target.value))}
            className="mt-1 w-full rounded-md border border-stone-300 px-2 py-1.5"
          />
        </label>
        <button
          type="submit"
          disabled={pending}
          className="col-span-2 rounded-md bg-blue-700 px-3 py-2 text-sm font-medium text-white hover:bg-blue-800 disabled:opacity-60"
        >
          {pending ? "Menghitung…" : "Cari lokasi cabang"}
        </button>
      </form>

      {result && (
        <div className="space-y-2" data-testid="branch-result">
          <ol className="space-y-2">
            {result.cabang.map((b, i) => (
              <li key={b.h3}>
                <button
                  onClick={() => onPick(b.lat, b.lon)}
                  className="flex w-full items-start gap-3 rounded-lg border border-stone-200 p-2 text-left hover:bg-stone-50"
                >
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-blue-700 text-xs font-semibold text-white">
                    {i + 1}
                  </span>
                  <span className="min-w-0 flex-1 text-sm">
                    <span className="flex items-center justify-between gap-2">
                      <span className="truncate font-medium text-stone-800">{b.area ?? "Tanpa nama desa"}</span>
                      <span className={`shrink-0 rounded-full px-2 text-xs ${LABEL_STYLE[b.label]}`}>{b.skor}</span>
                    </span>
                    <span className="block text-xs text-stone-500">
                      {fmtInt(b.populasi_tangkapan)} jiwa di area tangkapan
                      {b.jarak_cabang_terdekat_km != null && ` · ${fmt(b.jarak_cabang_terdekat_km, 1)} km dari cabang terdekat`}
                      {b.skor < b.skor_awal && ` · skor awal ${b.skor_awal}, turun karena berbagi pasar`}
                    </span>
                  </span>
                </button>
              </li>
            ))}
          </ol>
          <p className="text-xs text-stone-500">{result.catatan}</p>
        </div>
      )}
    </div>
  )
}
