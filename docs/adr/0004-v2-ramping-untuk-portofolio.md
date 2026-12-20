# 0004. Bangun ulang sebagai v2 yang ramping untuk portofolio

| | |
| --- | --- |
| Status | Diterima |
| Tanggal | 2026-12-20 |
| Terkait | [spec v2](../specs/v2-denpasar.md), [docs/competitive_analysis.md](../competitive_analysis.md) |

## Konteks

- **Pesaing:** riset Desember 2026 menemukan pemain lokal yang sudah menjual konsep yang sama. PetaAI (skor 0–100, Rp 200.000 per analisis, 38 provinsi) dan GeoBiz Analytics (Pulau Jawa) menyasar UMKM. Bhumi Varta (LOKASI Intelligence) melayani enterprise dan franchise. Klaim di `business_concept.md` bahwa belum ada aplikasi publik di Indonesia sudah tidak berlaku.
- **Kondisi v1:**
  - ±33 ribu baris kode: backend ±8.400, tes backend ±8.200, frontend ±16.400. Ada 25 halaman frontend, banyak di antaranya halaman uji atau demo.
  - Tugas 17–20 di spec v1 (tes, deploy, integrasi) belum selesai.
  - ±30 skrip sementara di root `backend/` dan dua folder migrasi.
  - Semua data masih dummy.
- Tanpa data eksklusif atau akses ke pembeli, peluang komersialnya kecil. Sebagai portofolio, proyek ini bernilai, tapi hanya bila kodenya bisa dijelaskan, datanya nyata, dan demonya bisa dibuka.

## Keputusan

1. Proyek diposisikan sebagai **portofolio**, bukan produk komersial.
2. Aplikasi **dibangun ulang sebagai v2 yang ramping** di branch `v2`. Logika inti v1 (konsep skor, H3, greedy multi-cabang, komponen peta) dibawa setelah ditinjau. Fitur di luar 3 fitur inti dibuang.
3. Commit terakhir v1 diberi tag `v1-final` sebelum v2 di-merge ke `main`.

## Pilihan lain yang ditimbang

- **Lanjutkan v1 apa adanya ke tugas 17–20:** fitur yang tidak perlu ikut dites dan dirawat, dan kodenya terlalu besar untuk dijelaskan di wawancara.
- **Rapikan v1 tanpa membangun ulang:** membuang ±75% kode sambil menjaga sisanya tetap jalan kemungkinan lebih lama daripada membangun kerangka baru dan memindahkan inti yang bagus.
- **Mulai repo baru dari nol:** riwayat v1 dan cerita evolusinya hilang, dan logika inti yang sudah ada harus ditulis ulang.
- **Lanjut sebagai produk komersial:** butuh data eksklusif atau akses ke pembeli yang belum ada. Bisa ditinjau ulang lewat ADR baru bila hal itu berubah.

## Akibat

- Target ukuran kode ±5–8 ribu baris, dengan tes yang benar-benar lulus.
- Fitur v1 seperti login, langganan, ekspor, dan perbandingan hilang dari v2 (ADR 0007).
- `.kiro/specs/location-intelligence-mvp/` menjadi arsip v1 dan tidak lagi diperbarui.
- Pekerjaan yang belum di-commit di `main` per 2026-12-20 (penulisan ulang heatmap, perubahan CORS dan rate limit untuk pengujian) perlu diputuskan: di-commit sebagai v1-final setelah perubahan khusus pengujian dikembalikan, atau dibuang.
