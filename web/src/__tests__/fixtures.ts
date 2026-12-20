import type { MultiBranchResult, ScoreResult } from "@/lib/api"

export const score: ScoreResult = {
  kota: "uji",
  kategori: "kopi",
  titik: { lat: -8.65, lon: 115.22 },
  h3: "8995a4c1c8bffff",
  skor: 77,
  label: "Tinggi",
  kelengkapan_data: "rendah",
  faktor: [
    { faktor: "populasi", mentah: { populasi: 16538 }, nilai: 0.9, bobot: 0.25, kontribusi: 22.4 },
    { faktor: "kejenuhan", mentah: { kompetitor: 12, per_1000_penduduk: 0.7 }, nilai: 0.58, bobot: 0.25, kontribusi: 14.5 },
    { faktor: "aktivitas", mentah: { poi: 437 }, nilai: 0.83, bobot: 0.2, kontribusi: 16.6 },
    { faktor: "pembangkit", mentah: { poi: 63 }, nilai: 0.74, bobot: 0.2, kontribusi: 14.8 },
    { faktor: "akses", mentah: { jalan_berbobot_m: 48000, jarak_jalan_utama_m: 86 }, nilai: 0.83, bobot: 0.1, kontribusi: 8.3 },
  ],
  area: { desa: "Desa Uji", kecamatan: "Kec Uji" },
  kompetitor_terdekat: [
    { name: "Kopi Satu", source: "overture", raw_category: "coffee_shop", confidence: 0.9, lat: -8.65, lon: 115.22, jarak_m: 40 },
    { name: null, source: "osm", raw_category: null, confidence: null, lat: -8.651, lon: 115.221, jarak_m: 180 },
  ],
  area_tangkapan: { radius_k: 2, sel: 19, geometri: { type: "Polygon", coordinates: [] } },
  catatan: "Skor relatif terhadap sel lain di kota yang sama.",
}

export const branches: MultiBranchResult = {
  diminta: 3,
  didapat: 2,
  cabang: [
    { h3: "a", lat: -8.65, lon: 115.22, skor: 89, skor_awal: 89, label: "Tinggi", area: "Dauh Puri", populasi_tangkapan: 7364, jarak_cabang_terdekat_km: null, tumpang_tindih_tangkapan: 0 },
    { h3: "b", lat: -8.63, lon: 115.23, skor: 61, skor_awal: 74, label: "Sedang", area: null, populasi_tangkapan: 3000, jarak_cabang_terdekat_km: 2.4, tumpang_tindih_tangkapan: 0.1 },
  ],
  catatan: "Tidak dijamin optimal. Jumlah cabang kurang dari yang diminta.",
}
