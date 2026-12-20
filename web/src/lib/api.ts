// Klien API v2 (lihat api/README.md dan spec v2 §5.8).

export const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "")

export type Label = "Rendah" | "Sedang" | "Tinggi"
export type Quality = "rendah" | "sedang" | "tinggi"
export type FactorName = "populasi" | "kejenuhan" | "aktivitas" | "pembangkit" | "akses"

export interface CategoryInfo {
  slug: string
  label: string
  kelengkapan_data: "normal" | "diduga_kurang"
  radius_tangkapan_k: number
  bobot: Record<FactorName, number>
  pembangkit: string[]
}

export interface City {
  slug: string
  nama: string
  tanggal_snapshot: string
  h3_res: number
  display_res: number
  kategori: CategoryInfo[]
  label_skor: { rendah_di_bawah: number; tinggi_mulai: number }
  bbox: [number, number, number, number]
  pusat: [number, number]
}

export interface Factor {
  faktor: FactorName
  mentah: Record<string, number>
  nilai: number
  bobot: number
  kontribusi: number
}

export interface Competitor {
  name: string | null
  source: "overture" | "osm"
  raw_category: string | null
  confidence: number | null
  lat: number
  lon: number
  jarak_m: number
}

export interface ScoreResult {
  kota: string
  kategori: string
  titik: { lat: number; lon: number }
  h3: string
  skor: number
  label: Label
  kelengkapan_data: Quality
  faktor: Factor[]
  area: { desa: string | null; kecamatan: string | null }
  kompetitor_terdekat: Competitor[]
  area_tangkapan: { radius_k: number; sel: number; geometri: GeoJSON.Geometry }
  catatan: string
}

export interface TopArea {
  peringkat: number
  h3: string
  skor: number
  label: Label
  kelengkapan_data: Quality
  desa: string | null
  kecamatan: string | null
  lat: number
  lon: number
}

export interface Branch {
  h3: string
  lat: number
  lon: number
  skor: number
  skor_awal: number
  label: Label
  area: string | null
  populasi_tangkapan: number
  jarak_cabang_terdekat_km: number | null
  tumpang_tindih_tangkapan: number
}

export interface MultiBranchResult {
  diminta: number
  didapat: number
  cabang: Branch[]
  catatan: string
}

export interface Source {
  nama: string
  lisensi: string
  dipakai_untuk: string
}

export interface Sources {
  kota: string
  tanggal_snapshot: string
  sumber: Source[]
  ringkasan: {
    luas_km2: number | null
    kecamatan: number | null
    desa: number | null
    penduduk: number | null
    sel_h3: number | null
    poi_dipakai: number | null
    poi_per_kategori: Record<string, number>
    pembangkit: Record<string, number>
    panjang_jalan_km: number | null
  }
}

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message)
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(`${API_URL}/api/v1${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    })
  } catch {
    throw new ApiError(0, "API tidak bisa dihubungi. Pastikan server API berjalan.")
  }
  if (!res.ok) {
    let message = `Permintaan gagal (${res.status})`
    try {
      const body = await res.json()
      if (typeof body.detail === "string") message = body.detail
      else if (Array.isArray(body.detail)) message = "Masukan tidak valid."
    } catch {
      /* respons bukan JSON */
    }
    throw new ApiError(res.status, message)
  }
  return res.json() as Promise<T>
}

const qs = (params: Record<string, string | number>) =>
  "?" + new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])).toString()

export const api = {
  cities: () => request<City[]>("/cities"),
  sources: (city: string) => request<Sources>(`/cities/${encodeURIComponent(city)}/sources`),
  score: (city: string, category: string, lat: number, lon: number) =>
    request<ScoreResult>("/score", { method: "POST", body: JSON.stringify({ city, category, lat, lon }) }),
  heatmap: (city: string, category: string, res: number) =>
    request<GeoJSON.FeatureCollection>("/heatmap" + qs({ city, category, res, format: "geojson" })),
  topAreas: (city: string, category: string, limit = 10) =>
    request<{ area: TopArea[] }>("/top-areas" + qs({ city, category, limit })),
  multiBranch: (city: string, category: string, n: number, min_distance_km: number) =>
    request<MultiBranchResult>("/multi-branch", {
      method: "POST",
      body: JSON.stringify({ city, category, n, min_distance_km }),
    }),
}
