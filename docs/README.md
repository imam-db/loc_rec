# Peta dokumen

## Dokumen yang aktif

| Dokumen | Isi |
| --- | --- |
| [../CHANGELOG.md](../CHANGELOG.md) | **Apa** yang berubah, per commit atau PR. Terbaru di atas |
| [adr/](adr/README.md) | **Kenapa** keputusan besar diambil (Architecture Decision Records) |
| [specs/](specs/) | Rincian teknis fitur, ditulis sebelum implementasi |
| [specs/v2-denpasar.md](specs/v2-denpasar.md) | Spesifikasi v2 ramping, kota Denpasar |
| [roadmap.md](roadmap.md) | Rencana dan status fitur |
| [../pipeline/README.md](../pipeline/README.md) | Pipeline data v2: tahap, keluaran, menambah kota |
| [../api/README.md](../api/README.md) | API v2: menjalankan, endpoint, tes |
| [../deploy/README.md](../deploy/README.md) | Deploy demo v2 ke Cloudflare (Worker + Containers) |
| [../web/README.md](../web/README.md) | Frontend v2: menjalankan, struktur |

## Dokumen produk awal (konteks v1)

Ditulis saat v1 direncanakan untuk Surabaya sebagai produk komersial. Masih berguna sebagai latar belakang, tapi **arah terkini mengikuti ADR dan spec v2** bila ada perbedaan.

| Dokumen | Isi | Catatan |
| --- | --- | --- |
| [business_concept.md](business_concept.md) | Konsep bisnis dan fitur | Klaim "belum ada aplikasi sejenis di Indonesia" sudah tidak berlaku (ADR 0004) |
| [competitive_analysis.md](competitive_analysis.md) | Analisis pesaing | Belum memuat PetaAI, GeoBiz, MAPID, Posisi (lihat ADR 0004) |
| [data_strategy.md](data_strategy.md) | Strategi data | Sumber data v2 ada di ADR 0006 |
| [prd_1.md](prd_1.md) – [prd_4.md](prd_4.md) | PRD per fitur | |
| [tech_architecture.md](tech_architecture.md) | Arsitektur v1 | Arsitektur v2 ada di spec v2 §5 |
| [testing_strategy.md](testing_strategy.md), [deployment_guide.md](deployment_guide.md), [design_system.md](design_system.md) | Strategi tes, deploy, desain | |
| [user_research.md](user_research.md), [moscow_prioritization.md](moscow_prioritization.md), [risk_assessment.md](risk_assessment.md) | Riset pengguna, prioritas, risiko | |

Dokumen v1 lain: `.kiro/` (spec dan steering Kiro), `backend/docs/` (heatmap, optimasi, monitoring, Redis), `DOCKER_SETUP.md`, `WARP.md`.

## Alur kerja

1. **Fitur menengah ke atas:** tulis spec di `docs/specs/` sebelum mulai coding.
2. **Keputusan yang sulit diubah nanti** (teknologi, format data, arsitektur, keamanan, sumber data, menolak sebuah pilihan): tulis ADR baru dari [adr/templat.md](adr/templat.md) dan tambahkan ke daftar di [adr/README.md](adr/README.md).
3. **Setiap commit atau PR** memperbarui `CHANGELOG.md`: baris di tabel ringkasan dan rincian Ditambah / Diubah / Diperbaiki.
4. Bila status fitur berubah, perbarui [roadmap.md](roadmap.md).
