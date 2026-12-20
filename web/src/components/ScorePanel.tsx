import type { ScoreResult } from "@/lib/api"
import { FACTOR_HELP, FACTOR_LABEL, LABEL_STYLE, QUALITY_TEXT, fmt, fmtInt, scoreColor } from "@/lib/format"

function rawSummary(f: ScoreResult["faktor"][number]): string {
  const m = f.mentah
  switch (f.faktor) {
    case "populasi":
      return `${fmtInt(m.populasi)} jiwa`
    case "kejenuhan":
      return `${fmtInt(m.kompetitor)} kompetitor · ${fmt(m.per_1000_penduduk, 2)} per 1.000 jiwa`
    case "aktivitas":
      return `${fmtInt(m.poi)} tempat`
    case "pembangkit":
      return `${fmtInt(m.poi)} tempat`
    case "akses":
      return `${fmt(m.jalan_berbobot_m / 1000, 1)} km jalan berbobot · ${fmtInt(m.jarak_jalan_utama_m)} m ke jalan utama`
  }
}

export function ScorePanel({ result, categoryLabel }: { result: ScoreResult; categoryLabel: string }) {
  const area = [result.area.desa, result.area.kecamatan].filter(Boolean).join(", ")
  const radiusM = result.area_tangkapan.radius_k * 300
  return (
    <div className="space-y-5" data-testid="score-panel">
      <div className="flex items-center gap-4">
        <div
          className="flex h-20 w-20 shrink-0 items-center justify-center rounded-2xl text-3xl font-bold text-stone-900"
          style={{ backgroundColor: scoreColor(result.skor) }}
          aria-label={`Skor ${result.skor} dari 100`}
        >
          {result.skor}
        </div>
        <div className="min-w-0">
          <span className={`inline-block rounded-full px-2.5 py-0.5 text-sm font-medium ${LABEL_STYLE[result.label]}`}>
            Prospek {result.label.toLowerCase()}
          </span>
          <p className="mt-1 truncate text-sm text-stone-600">{area || "Area tanpa nama desa"}</p>
          <p className="text-xs text-stone-500">
            {categoryLabel} · area tangkapan ±{radiusM} m
          </p>
        </div>
      </div>

      <div
        className={`rounded-lg border px-3 py-2 text-sm ${
          result.kelengkapan_data === "rendah"
            ? "border-amber-300 bg-amber-50 text-amber-900"
            : "border-stone-200 bg-stone-50 text-stone-700"
        }`}
      >
        <strong className="font-medium">Kelengkapan data: {result.kelengkapan_data}.</strong>{" "}
        {QUALITY_TEXT[result.kelengkapan_data]}
      </div>

      <section>
        <h3 className="mb-2 text-sm font-semibold text-stone-800">Rincian faktor</h3>
        <ul className="space-y-3">
          {result.faktor.map((f) => (
            <li key={f.faktor} title={FACTOR_HELP[f.faktor]}>
              <div className="flex items-baseline justify-between text-sm">
                <span className="text-stone-800">{FACTOR_LABEL[f.faktor]}</span>
                <span className="tabular-nums text-stone-600">
                  +{fmt(f.kontribusi, 1)} <span className="text-stone-400">/ {Math.round(f.bobot * 100)}</span>
                </span>
              </div>
              <div className="mt-1 h-2 overflow-hidden rounded-full bg-stone-100">
                <div className="h-full rounded-full bg-blue-600" style={{ width: `${f.nilai * 100}%` }} />
              </div>
              <p className="mt-0.5 text-xs text-stone-500">{rawSummary(f)}</p>
            </li>
          ))}
        </ul>
        <p className="mt-2 text-xs text-stone-500">
          Bilah = posisi titik ini dibanding seluruh kota (persentil). Angka kanan = sumbangan ke skor / bobot maksimum.
        </p>
      </section>

      <section>
        <h3 className="mb-2 text-sm font-semibold text-stone-800">
          Kompetitor terdekat di area tangkapan
        </h3>
        {result.kompetitor_terdekat.length === 0 ? (
          <p className="text-sm text-stone-500">Tidak ada kompetitor sekategori yang tercatat.</p>
        ) : (
          <ul className="divide-y divide-stone-100 text-sm">
            {result.kompetitor_terdekat.map((c, i) => (
              <li key={i} className="flex justify-between gap-2 py-1.5">
                <span className="truncate text-stone-800">{c.name ?? "Tanpa nama"}</span>
                <span className="shrink-0 tabular-nums text-stone-500">{fmtInt(c.jarak_m)} m</span>
              </li>
            ))}
          </ul>
        )}
      </section>

      <p className="text-xs text-stone-500">{result.catatan}</p>
    </div>
  )
}
