import type { FactorName, Label, Quality } from "./api"

const nf = new Intl.NumberFormat("id-ID")
export const fmt = (n: number | null | undefined, digits = 0) =>
  n == null ? "–" : new Intl.NumberFormat("id-ID", { maximumFractionDigits: digits }).format(n)
export const fmtInt = (n: number) => nf.format(Math.round(n))

export const FACTOR_LABEL: Record<FactorName, string> = {
  populasi: "Populasi",
  kejenuhan: "Kejenuhan pasar",
  aktivitas: "Aktivitas",
  pembangkit: "Pembangkit keramaian",
  akses: "Akses jalan",
}

export const FACTOR_HELP: Record<FactorName, string> = {
  populasi: "Jumlah penduduk di area tangkapan",
  kejenuhan: "Kompetitor sekategori per 1.000 penduduk. Makin sedikit makin baik",
  aktivitas: "Jumlah semua tempat usaha dan fasilitas di area tangkapan",
  pembangkit: "Sekolah, kantor, penginapan, dan tempat lain yang mendatangkan orang",
  akses: "Kepadatan jalan dan jarak ke jalan utama",
}

export const QUALITY_TEXT: Record<Quality, string> = {
  tinggi: "Data di sekitar titik ini cukup lengkap.",
  sedang: "Sebagian besar tempat di sekitar titik ini punya tingkat keyakinan sedang di sumber data.",
  rendah: "Data untuk kategori atau area ini diduga kurang lengkap. Perlakukan skor sebagai gambaran kasar.",
}

/** Warna skor: tiga rentang sesuai label, dengan gradasi di dalam tiap rentang (spec §5.11). */
export const SCORE_STOPS: [number, string][] = [
  [0, "#e7e5e4"],
  [39, "#a8a29e"],
  [40, "#fde68a"],
  [69, "#f59e0b"],
  [70, "#5eead4"],
  [100, "#0f766e"],
]

export const LABEL_STYLE: Record<Label, string> = {
  Rendah: "bg-stone-200 text-stone-800",
  Sedang: "bg-amber-200 text-amber-900",
  Tinggi: "bg-teal-600 text-white",
}

export function scoreColor(score: number): string {
  for (let i = 1; i < SCORE_STOPS.length; i++) {
    const [s1, c1] = SCORE_STOPS[i]
    const [s0, c0] = SCORE_STOPS[i - 1]
    if (score <= s1) {
      if (s1 - s0 <= 1) return c1
      const t = (score - s0) / (s1 - s0)
      return mix(c0, c1, t)
    }
  }
  return SCORE_STOPS[SCORE_STOPS.length - 1][1]
}

function mix(a: string, b: string, t: number) {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16))
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16))
  return "#" + pa.map((v, i) => Math.round(v + (pb[i] - v) * t).toString(16).padStart(2, "0")).join("")
}
