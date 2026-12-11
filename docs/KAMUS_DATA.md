# 📒 Kamus data · Cut the Cable

Dibuat otomatis dari isi folder `data/` pada 11 Des 2026 20:01 WIB dengan `python -m src.kamus_data`. 5 berkas data, 48 kolom, 1.308 baris. Jenis kolom: 9 angka bulat, 5 angka desimal, 12 kategori, 22 teks.

| Berkas | Baris | Kolom | Jenis kolom |
|---|---:|---:|---|
| `data_center.csv` | 27 | 16 | 2 angka bulat, 3 angka desimal, 5 kategori, 6 teks |
| `kabel.csv` | 118 | 14 | 4 angka bulat, 3 kategori, 7 teks |
| `kabel_geo.json` | 118 | 5 | 3 kategori, 2 teks |
| `kabel_landing.csv` | 684 | 3 | 1 angka bulat, 2 teks |
| `landing_station.csv` | 361 | 10 | 2 angka bulat, 2 angka desimal, 1 kategori, 5 teks |

## `data_center.csv`

27 baris · 16 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | angka bulat | 27 | 27 | 1 | 27 | 1 · 2 · 3 |
| `nama` | teks | 27 | 27 |  |  | DCI Indonesia Kampus H1 (JK1-JK5) · DCI Indonesia Kampus H2 (Karawang) · NTT Jakarta 3 Data Center |
| `operator` | teks | 27 | 18 |  |  | DCI Indonesia · NTT Global Data Centers · Princeton Digital Group (PDG) |
| `lokasi` | teks | 27 | 24 |  |  | Cibitung (kawasan MM2100) · Kawasan industri Karawang · Cikarang |
| `kabupaten_kota` | kategori | 27 | 11 |  |  | Kab. Bekasi · Kota Batam · Kota Jakarta Selatan |
| `provinsi` | kategori | 27 | 5 |  |  | Jawa Barat · DKI Jakarta · Kepulauan Riau |
| `lat` | angka desimal | 27 | 24 | -7.29 | 1.18 | -6.28 · -6.37 · -6.33 |
| `lon` | angka desimal | 27 | 25 | 104.05 | 112.73 | 107.08 · 107.31 · 107.14 |
| `kapasitas_it_mw` | angka desimal | 27 | 21 | 2 | 1000 | 83 · 27 · 15 |
| `status` | kategori | 27 | 3 |  |  | beroperasi · rencana · dibangun |
| `tahun` | angka bulat | 27 | 14 | 2012 | 2030 | 2013 · 2023 · 2021 |
| `tipe` | kategori | 27 | 3 |  |  | kolokasi · hyperscale · cloud hyperscale |
| `keyakinan` | kategori | 27 | 3 |  |  | rendah · sedang · tinggi |
| `sumber` | teks | 27 | 26 |  |  | Pernyataan DCI 2024 (total 83 MW) & lip… · Direktori Baxtel (H2-01 15 MW + H2-02 1… · Siaran pers NTT 2021 (fase 1; total ren… |
| `url_sumber` | teks | 25 (92.6%) | 22 |  |  | https://southeastasiainfra.com/dci-indo… · https://baxtel.com/news/dci-indonesia-i… · https://baxtel.com/data-center/princeto… |
| `catatan` | teks | 25 (92.6%) | 23 |  |  | JK6 (~30-36 MW) menyusul 2026. Kampus t… · Lahan 791 ha; potensi sampai 600 MW. · Angka fase 1 dari ingatan liputan, belu… |

## `kabel.csv`

118 baris · 14 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | teks | 118 | 118 |  |  | balok · barat-timur-indonesia-1-bti-1 · barat-timur-indonesia-2-bti-2 |
| `nama` | teks | 118 | 118 |  |  | BALOK · Barat Timur Indonesia-1 (BTI-1) · Barat Timur Indonesia-2 (BTI-2) |
| `kategori` | kategori | 118 | 3 |  |  | domestik · transit · internasional |
| `status` | kategori | 118 | 2 |  |  | aktif · rencana |
| `tahun_rfs` | angka bulat | 115 (97.5%) | 30 | 1997 | 2030 | 2016 · 2028 · 2024 |
| `rfs` | teks | 115 (97.5%) | 83 |  |  | 2016 February · 2028 Q1 · 2024 Q1 |
| `panjang_km` | angka bulat | 109 (92.4%) | 97 | 4 | 50000 | 60 · 4500 · 11600 |
| `pemilik` | teks | 118 | 77 |  |  | XLSmart · Super Sistem (PT Super Sistem Data) · Biznet |
| `pemasok` | kategori | 71 (60.2%) | 14 |  |  | NEC · HMN Tech · ASN |
| `n_landing` | angka bulat | 118 | 18 | 1 | 33 | 2 · 6 · 10 |
| `n_landing_indonesia` | angka bulat | 118 | 14 | 0 | 20 | 2 · 6 · 10 |
| `negara` | teks | 118 | 54 |  |  | Indonesia · Australia\|Indonesia\|Singapore · Guam\|Indonesia\|Japan\|Philippines\|Singap… |
| `warna` | teks | 118 | 79 |  |  | #35bba4 · #939597 · #c46628 |
| `url` | teks | 118 | 118 |  |  | https://www.submarinecablemap.com/subma… · https://www.submarinecablemap.com/subma… · https://www.submarinecablemap.com/subma… |

## `kabel_geo.json`

118 baris · 5 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | teks | 118 | 118 |  |  | apcn-2 · apricot · apx-west |
| `nama` | teks | 118 | 118 |  |  | APCN-2 · Apricot · APX West |
| `kategori` | kategori | 118 | 3 |  |  | domestik · transit · internasional |
| `status` | kategori | 118 | 2 |  |  | aktif · rencana |
| `geometri` | kategori | 118 | 1 |  |  | MultiLineString |

## `kabel_landing.csv`

684 baris · 3 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id_kabel` | teks | 684 | 118 |  |  | apcn-2 · apricot · apx-west |
| `id_landing` | teks | 684 | 361 |  |  | chongming-china · lantau-island-china · shantou-china |
| `urutan` | angka bulat | 684 | 33 | 0 | 32 | 0 · 1 · 2 |

## `landing_station.csv`

361 baris · 10 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | teks | 361 | 361 |  |  | annaba-algeria · brisbane-qld-australia · darwin-nt-australia |
| `nama` | teks | 361 | 361 |  |  | Annaba, Algeria · Brisbane, QLD, Australia · Darwin, NT, Australia |
| `kota` | teks | 361 | 361 |  |  | Annaba · Brisbane · Darwin |
| `negara` | teks | 361 | 52 |  |  | Algeria · Australia · Bahrain |
| `lat` | angka desimal | 361 | 359 | -37.82 | 45.15 | 36.9 · -27.47 · -12.47 |
| `lon` | angka desimal | 361 | 359 | -158.24 | 159.95 | 7.76 · 153.02 · 130.84 |
| `wilayah` | kategori | 146 (40.4%) | 7 |  |  | Sumatra & Kepulauan Riau · Bali & Nusa Tenggara · Sulawesi |
| `n_kabel_aktif` | angka bulat | 361 | 14 | 0 | 14 | 3 · 0 · 1 |
| `n_kabel` | angka bulat | 361 | 17 | 1 | 22 | 3 · 1 · 5 |
| `url` | teks | 361 | 361 |  |  | https://www.submarinecablemap.com/landi… · https://www.submarinecablemap.com/landi… · https://www.submarinecablemap.com/landi… |
