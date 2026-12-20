"use client"

import { useQuery } from "@tanstack/react-query"
import Link from "next/link"
import { api, type FactorName } from "@/lib/api"
import { FACTOR_HELP, FACTOR_LABEL, fmt, fmtInt } from "@/lib/format"

const FACTORS: FactorName[] = ["populasi", "kejenuhan", "aktivitas", "pembangkit", "akses"]
const GENERATOR_LABEL: Record<string, string> = {
  pendidikan: "pendidikan",
  kantor: "kantor",
  penginapan: "penginapan",
  kesehatan: "kesehatan",
  belanja_wisata: "belanja dan wisata",
}

export default function Tentang() {
  const cities = useQuery({ queryKey: ["cities"], queryFn: api.cities })
  const city = cities.data?.[0]
  const sources = useQuery({
    queryKey: ["sources", city?.slug],
    queryFn: () => api.sources(city!.slug),
    enabled: !!city,
  })
  const r = sources.data?.ringkasan

  return (
    <main className="mx-auto max-w-3xl px-5 py-10 text-stone-800">
      <Link href="/" className="text-sm text-blue-700 hover:underline">
        ← Kembali ke peta
      </Link>
      <h1 className="mt-4 text-2xl font-semibold text-stone-900">Tentang aplikasi ini</h1>
      <p className="mt-3 leading-relaxed">
        Aplikasi ini memberi <strong>skor prospek 0–100</strong> untuk membuka jenis usaha tertentu di sebuah titik
        {city ? ` di ${city.nama}` : ""}. Kota dibagi menjadi sel heksagon kecil (H3 resolusi 9, ±0,1 km², jarak antar
        pusat ±300 m). Tiap sel dinilai dari data terbuka, lalu dibandingkan dengan sel lain di kota yang sama.
      </p>
      {cities.isError && <p className="mt-4 text-red-700">{cities.error.message}</p>}

      <h2 className="mt-8 text-lg font-semibold text-stone-900">Cara skor dihitung</h2>
      <ol className="mt-3 list-decimal space-y-2 pl-5 leading-relaxed">
        <li>
          Untuk tiap sel, hitung lima faktor di <strong>area tangkapannya</strong>: sel itu dan cincin sel di
          sekitarnya (±600 m, atau ±300 m untuk usaha yang biasa didatangi dengan jalan kaki).
        </li>
        <li>
          Ubah tiap faktor menjadi <strong>persentil di dalam kota</strong> (0–1). Untuk kejenuhan pasar, urutannya
          dibalik: makin sedikit kompetitor per penduduk, makin baik.
        </li>
        <li>
          Jumlahkan dengan bobot per jenis usaha, lalu kalikan 100. Label: Rendah di bawah{" "}
          {city?.label_skor.rendah_di_bawah ?? 40}, Tinggi mulai {city?.label_skor.tinggi_mulai ?? 70}.
        </li>
      </ol>
      <ul className="mt-4 space-y-1 text-sm">
        {FACTORS.map((f) => (
          <li key={f}>
            <strong>{FACTOR_LABEL[f]}:</strong> {FACTOR_HELP[f]}.
          </li>
        ))}
      </ul>

      {city && (
        <div className="mt-5 overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-stone-300 text-left">
                <th className="py-2 pr-3 font-medium">Jenis usaha</th>
                {FACTORS.map((f) => (
                  <th key={f} className="px-2 py-2 text-right font-medium">
                    {FACTOR_LABEL[f]}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {city.kategori.map((k) => (
                <tr key={k.slug} className="border-b border-stone-100">
                  <td className="py-2 pr-3">
                    {k.label}
                    <span className="block text-xs text-stone-500">
                      pembangkit: {k.pembangkit.map((g) => GENERATOR_LABEL[g] ?? g).join(", ")}
                    </span>
                  </td>
                  {FACTORS.map((f) => (
                    <td key={f} className="px-2 py-2 text-right tabular-nums">
                      {Math.round(k.bobot[f] * 100)}%
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          <p className="mt-2 text-xs text-stone-500">
            Bobot adalah pilihan awal pembuat aplikasi, bukan hasil pelatihan dengan data omzet. Semuanya disimpan di
            berkas konfigurasi kota dan bisa diubah.
          </p>
        </div>
      )}

      <h2 className="mt-8 text-lg font-semibold text-stone-900">Multi-cabang</h2>
      <p className="mt-3 leading-relaxed">
        Cabang dipilih satu per satu, mulai dari sel dengan skor tertinggi. Kandidat berikutnya harus berjarak minimal
        sesuai pilihan. Setelah sebuah cabang dipilih, penduduk di area tangkapannya dianggap sudah terlayani, sehingga
        sel di sekitarnya dinilai ulang dengan skor lebih rendah. Cara ini cepat tapi <strong>tidak dijamin optimal</strong>.
      </p>

      <h2 className="mt-8 text-lg font-semibold text-stone-900">Keterbatasan</h2>
      <ul className="mt-3 list-disc space-y-2 pl-5 leading-relaxed">
        <li>Skor bersifat relatif di dalam kota. Skor 80 berarti lebih baik dari sebagian besar area lain, bukan jaminan laris.</li>
        <li>Tidak ada data omzet, harga sewa, daya beli, atau arus lalu lintas. Faktor tanpa sumber data nyata sengaja tidak dipakai.</li>
        <li>Data tempat usaha dari peta terbuka tidak lengkap dan bisa usang. Tiap hasil disertai indikator kelengkapan data.</li>
        {city?.kategori
          .filter((k) => k.kelengkapan_data === "diduga_kurang")
          .map((k) => (
            <li key={k.slug}>Jumlah {k.label.toLowerCase()} di sumber data diduga kurang dari kenyataan, jadi skornya hanya gambaran kasar.</li>
          ))}
        <li>Sebaran penduduk berasal dari model raster, disesuaikan ke total penduduk resmi per desa. Pendatang yang tidak tercatat tidak terhitung.</li>
      </ul>

      {r && (
        <>
          <h2 className="mt-8 text-lg font-semibold text-stone-900">Ringkasan data</h2>
          <dl className="mt-3 grid grid-cols-2 gap-x-6 gap-y-2 text-sm sm:grid-cols-3">
            <Stat label="Luas kota" value={`${fmt(r.luas_km2, 1)} km²`} />
            <Stat label="Kecamatan / desa" value={`${fmt(r.kecamatan)} / ${fmt(r.desa)}`} />
            <Stat label="Penduduk resmi" value={r.penduduk ? fmtInt(r.penduduk) : "–"} />
            <Stat label="Sel H3 dinilai" value={fmt(r.sel_h3)} />
            <Stat label="Tempat (POI) dipakai" value={fmt(r.poi_dipakai)} />
            <Stat label="Panjang jalan" value={`${fmt(r.panjang_jalan_km, 0)} km`} />
            {city?.kategori.map((k) => (
              <Stat key={k.slug} label={k.label} value={`${fmt(r.poi_per_kategori[k.slug])} tempat`} />
            ))}
          </dl>
          <p className="mt-2 text-xs text-stone-500">Data diambil pada {sources.data?.tanggal_snapshot}.</p>
        </>
      )}

      <h2 className="mt-8 text-lg font-semibold text-stone-900">Sumber data dan lisensi</h2>
      <ul className="mt-3 space-y-3 text-sm">
        {sources.data?.sumber.map((s) => (
          <li key={s.nama}>
            <strong>{s.nama}</strong> · {s.dipakai_untuk}
            <span className="block text-stone-600">{s.lisensi}</span>
          </li>
        ))}
        <li>
          <strong>Peta dasar</strong> · OpenFreeMap, © OpenMapTiles, data © kontributor OpenStreetMap
        </li>
      </ul>
    </main>
  )
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-stone-500">{label}</dt>
      <dd className="font-medium tabular-nums">{value}</dd>
    </div>
  )
}
