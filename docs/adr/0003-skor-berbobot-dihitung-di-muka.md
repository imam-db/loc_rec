# 0003. Skor lokasi berbobot per kategori, dihitung di muka

| | |
| --- | --- |
| Status | Diterima (dicatat ulang 2026-12-20 dari keputusan v1). Rumus faktor diganti di v2, lihat Akibat |
| Tanggal | 2025-08-31 |
| Terkait | commit `37b8af3`, `2e6d6e6`; `backend/app/services/scoring.py`, `heatmap.py`; [spec v2 §5.4](../specs/v2-denpasar.md) |

## Konteks

Pengguna butuh satu angka yang mudah dipahami ("seberapa bagus titik ini untuk usaha X"), tapi juga alasannya. Heatmap seluruh kota harus tampil cepat.

## Keputusan

- Skor 0–100 adalah **jumlah berbobot dari beberapa faktor** yang dinormalisasi. Bobotnya **berbeda per kategori usaha**.
- Setiap faktor ditampilkan ke pengguna beserta pengaruhnya (positif/negatif).
- Skor seluruh sel **dihitung di muka** (precompute) dan disimpan, bukan dihitung saat permintaan heatmap datang.

## Pilihan lain yang ditimbang

- **Model machine learning:** tidak ada data label (omzet atau keberhasilan usaha) untuk melatihnya, dan hasilnya sulit dijelaskan.
- **Hitung saat diminta:** sederhana, tapi heatmap seluruh kota menjadi lambat.

## Akibat

- Transparan dan mudah dijelaskan, tapi bobotnya berupa asumsi, bukan hasil belajar dari data.
- Skor harus dihitung ulang setiap data atau bobot berubah.
- **Untuk v2:** konsepnya tetap. Yang diganti: faktor `income_proxy` dan `risk_score` dibuang (tidak ada data nyata), kompetitor dihitung per kategori sebagai "kejenuhan", normalisasi memakai persentil di dalam kota, dan bobot dipindah ke file konfigurasi. Rinciannya di spec v2 §5.4.
