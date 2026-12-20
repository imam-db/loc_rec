# 0007. v2 tanpa login, langganan, dan Redis

| | |
| --- | --- |
| Status | Diusulkan |
| Tanggal | 2026-12-20 |
| Terkait | [ADR 0004](0004-v2-ramping-untuk-portofolio.md), [spec v2 §1 dan §5.1](../specs/v2-denpasar.md) |

## Konteks

v1 punya pendaftaran, login JWT, paket langganan dengan kuota, admin panel, monitoring, error tracking, dan cache Redis. Untuk portofolio:
- Pengunjung demo tidak mau mendaftar hanya untuk mencoba.
- Fitur akun dan langganan menambah banyak kode, tes, dan permukaan keamanan, tanpa menunjukkan inti proyek (analisis geospasial).
- Data v2 kecil (±1.500 hexagon × 4 kategori) dan sudah dihitung di muka, jadi tidak butuh cache terpisah.

## Keputusan

v2 **tidak memiliki** login, akun, langganan, kuota, admin panel, atau Redis. Perlindungan demo cukup dengan pembatasan laju per IP di API dan cache HTTP untuk respons heatmap.

## Pilihan lain yang ditimbang

- **Pertahankan login dengan akun demo bawaan:** tetap menambah kode dan gesekan bagi pengunjung.
- **Pertahankan Redis untuk cache:** menambah satu layanan yang harus di-hosting, padahal query PostGIS untuk data sekecil ini sudah cepat.

## Akibat

- Kode dan hosting jauh lebih sederhana: cukup frontend, API, dan database.
- Kemampuan auth yang pernah dibuat di v1 tidak terlihat di v2. Kodenya tetap ada di riwayat git dan tag `v1-final`.
- Bila nanti perlu fitur per pengguna (mis. menyimpan analisis), keputusan ini ditinjau lewat ADR baru.
