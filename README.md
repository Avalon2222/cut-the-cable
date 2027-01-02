# ✂️ Cut the Cable

[![tests](https://github.com/Avalon2222/cut-the-cable/actions/workflows/tests.yml/badge.svg)](https://github.com/Avalon2222/cut-the-cable/actions/workflows/tests.yml) [![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://cut-the-cable.streamlit.app)

> Peta kabel internet bawah laut yang menghubungkan Indonesia ke dunia dan antar pulau, lengkap dengan simulasi:
> **kalau satu kabel, satu landing station, atau satu area laut bermasalah, daerah mana yang kehilangan jalur?**
> Dibangun dari data publik Submarine Cable Map (TeleGeography) dengan Python, pandas, networkx, Plotly, dan Streamlit.

## 🇬🇧 In English

**Cut one cable. Watch who goes dark.** An interactive map of the 118 submarine cables that connect Indonesia to the world and to itself, with a what-if simulator: cut a cable, knock out a landing station, or hit one stretch of sea, and see which coastal towns lose their route out.

- **Simulate** four kinds of failure, from a single cable to a whole sea area like the Sunda Strait.
- **Model** the network as a graph (networkx) and find which landing stations get cut off.
- **See** where Indonesia's international cables actually land, country by country.
- **Spot** the weak points: landing stations that hang on a single cable.

**Built with:** Python, networkx, pandas, Plotly, Streamlit  
**Data:** TeleGeography Submarine Cable Map (public), with a script that rebuilds the dataset  
**Engineering:** Graph and scenario modules covered by pytest, CI on GitHub Actions

*The rest of this README is in Indonesian.*

**🚀 Coba langsung di browser:** [cut-the-cable.streamlit.app](https://cut-the-cable.streamlit.app)

![Peta kabel](docs/screenshots/01_peta.png)

> ℹ️ **Disclaimer.** Data kabel dan landing station berasal dari **Submarine Cable Map (TeleGeography)**, sumber publik
> yang dirangkum dari pengumuman operator; jalur dan titik pendaratan adalah penyederhanaan, bukan koordinat presisi.
> Simulasi "kabel putus" adalah model konektivitas sederhana, bukan model kapasitas atau lalu lintas sebenarnya.
> Proyek ini edukatif dan portofolio pribadi, bukan dokumen resmi, serta tidak berafiliasi dengan instansi mana pun.

## Latar belakang

Hampir semua lalu lintas internet internasional bergerak lewat kabel serat optik di dasar laut, bukan satelit.
Untuk negara kepulauan seperti Indonesia, kabel yang sama juga menjadi tulang punggung antar pulau. Setiap beberapa
bulan ada berita kabel putus: jangkar kapal di Batam, gempa di Selat Makassar, pengerukan di Teluk Jakarta, dan
internet satu kota melambat berhari-hari.

Pertanyaannya sederhana tetapi jarang dijawab dengan data: **kabel apa saja yang menghubungkan Indonesia, lewat mana,
dan apa yang terjadi kalau salah satunya mati?** Ternyata datanya terbuka. TeleGeography memublikasikan daftar kabel,
landing station, pemilik, dan geometri jalurnya lewat API publik. Dengan teori graf dasar, pertanyaan "siapa yang gelap"
bisa dihitung sendiri dalam sepersekian detik. Proyek ini sekaligus menjadi latihan graf (komponen terhubung), geometri
komputasi sederhana (potongan garis vs persegi), dan membuat peta interaktif dari GeoJSON.

## 🚀 Mulai dari sini

**Wilayah mana di Indonesia yang ikut gelap kalau kabel laut tertentu putus?** Buka aplikasinya, lalu coba tiga langkah ini:

1. **🗺️ The map**: Lihat jaringan kabel laut Indonesia, lalu sorot satu kabel untuk melihat jalurnya.
2. **✂️ Cut the cable**: Pilih kabel yang diputus, lalu lihat wilayah mana yang kehilangan sambungan.
3. **🌏 Gateways**: Lihat ke negara mana saja kabel internasional Indonesia tersambung.

Langkah yang sama juga tampil di aplikasi, di expander **🚀 Mulai dari sini** di atas deretan tab.

## Fitur

| Tab | Isi |
|---|---|
| 🗺️ The map | Semua kabel yang mendarat di Indonesia (internasional biru, domestik oranye) plus kabel kawasan yang hanya lewat, landing station dengan ukuran sesuai jumlah kabel, lapisan data center opsional, sorot satu kabel untuk melihat pemilik, panjang, tahun, dan daftar pendaratannya |
| ✂️ Cut the cable | Simulasi dengan empat cara memutus: pilih kabel sendiri, satu landing station mati, semua kabel ke satu negara, atau gangguan di satu area laut (Selat Sunda, Batam-Singapura, Selat Malaka, Teluk Jakarta, Selat Lombok, Selat Makassar, Laut Sulawesi, Laut Banda). Hasil: peta status per landing station, jumlah "gelap total", "terputus dari dunia", "rentan", pintu keluar internasional yang tersisa, dan rincian per wilayah |
| 🌏 Gateways | Negara tujuan kabel internasional Indonesia dan persentasenya, diagram sankey landing station → negara, serta linimasa tahun siap pakai setiap kabel |
| 🏝️ Landing stations | Landing station per wilayah, berapa persen yang hanya punya satu kabel, sebaran jumlah kabel, dan tabel lengkap |
| 📋 Data & Sources | Sumber, definisi, keterbatasan, dan tombol download CSV/GeoJSON |
| 🧭 How it works | Diagram alur data → graf → simulasi dan peran setiap modul |
| 🎓 Learning mode | Toggle di sidebar: setiap tab menampilkan expander berisi penjelasan, rumus, dan potongan kode |

![Simulasi area laut](docs/screenshots/03_cut_area.png)
![Gateway](docs/screenshots/05_gateways.png)

## Cara menjalankan

```bash
git clone https://github.com/Avalon2222/cut-the-cable.git
cd cut-the-cable
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Aplikasi membaca snapshot di `data/` sehingga berjalan tanpa internet. Jalankan pengujian
dengan `python -m pytest tests/ -v` (59 tes, tanpa internet). Untuk memperbarui data dari Submarine Cable Map:
`python scripts/bangun_data.py` (±1 menit).

## Cara kerja (ringkas)

```mermaid
flowchart LR
    T[Submarine Cable Map API<br/>713 kabel · 1.928 landing station] --> B[scripts/bangun_data.py<br/>saring Indonesia + kawasan]
    B --> D[(data/<br/>kabel · landing_station · relasi · geo)]
    D --> W[src/wilayah.py<br/>lat/lon → 7 wilayah]
    D --> S[src/skenario.py<br/>manual · stasiun · negara · kotak laut]
    S --> J[src/jaringan.py<br/>graf networkx: simpul landing station,<br/>sisi kabel + sisi darat]
    W --> J
    J --> A[app.py<br/>peta, metrik, sankey, tabel]
```

| Modul | Yang dilakukan |
|---|---|
| `scripts/bangun_data.py` | Unduh daftar kabel, detail per kabel, dan geometri; saring kabel yang mendarat di Indonesia atau melintas kotak perairan Indonesia; simpan CSV/GeoJSON ringkas |
| `src/muat_data.py` | Baca data dengan tipe yang benar; pencarian kabel ↔ landing station |
| `src/wilayah.py` | Aturan kotak lintang-bujur untuk tujuh wilayah besar |
| `src/skenario.py` | Empat cara memilih kabel yang diputus, termasuk uji ruas garis vs persegi (Liang-Barsky) untuk skenario area laut |
| `src/jaringan.py` | Graf: simpul landing station, sisi untuk setiap pasangan landing station dalam satu kabel, sisi darat untuk tetangga senegara < radius; simulasi, status, ringkasan wilayah, gateway, linimasa |
| `app.py` | UI Streamlit: sidebar, peta Plotly `Scattermap`, metrik, sankey, tabel, learning mode |

Definisi yang dipakai:

- **Kabel internasional** = minimal satu landing station di Indonesia dan satu di luar negeri. **Domestik** = semua di Indonesia.
  **Kawasan** = tidak mendarat di Indonesia tetapi melintas kotak 94–142° BT, 12° LS–8° LU (hanya konteks peta).
- **Putus** = kabel dianggap mati seluruhnya, karena data publik tidak menyimpan segmen mana yang menghubungkan kota mana.
- **Sambungan darat** = dua landing station senegara yang berjarak kurang dari radius (bawaan 60 km) dianggap tersambung
  lewat serat optik darat. Radius bisa diatur 0–300 km di sidebar.
- **Status** setelah pemutusan: *Gelap total* (tidak ada kabel dan tidak ada jalur darat), *Terputus dari dunia* (kelompoknya
  tidak lagi punya jalur ke luar negeri), *Hidup lewat darat*, *Rentan (1 kabel tersisa)*, *Kehilangan jalur*, *Aman*.
- **Pintu keluar internasional** = jumlah kabel internasional berbeda yang masih bisa dicapai dari suatu landing station.

## Data

| Data | Sumber | Keterangan |
|---|---|---|
| Kabel, landing station, pemilik, panjang, RFS, geometri | [Submarine Cable Map](https://www.submarinecablemap.com) (TeleGeography), API publik `api/v3` | Snapshot November 2026: 713 kabel dunia → 74 mendarat di Indonesia (61 aktif, 13 rencana) + 44 kabel kawasan; 146 landing station di Indonesia. Lisensi CC BY-NC-SA 3.0 |
| Pembagian wilayah | `src/wilayah.py` | Aturan buatan sendiri, bukan batas administratif |
| Area laut skenario | `src/skenario.py` | Delapan kotak perkiraan |
| Lokasi data center | [dc-impact-dashboard](https://github.com/Avalon2222/dc-impact-dashboard) | 27 data center besar, lapisan peta opsional |

Rincian, lisensi, dan keterbatasan setiap sumber ada di [`data/SUMBER_DATA.md`](data/SUMBER_DATA.md).

## Yang ditemukan (snapshot November 2026)

- Dari **23 kabel internasional aktif**, **17 (74%)** mendarat di Singapura. Jalur yang tidak lewat Singapura hanya lima kabel pendek ke Malaysia dan SEA-US dari Manado ke Guam dan Amerika.
- **85 dari 133** landing station aktif hanya disinggahi **satu kabel**. Di Sulawesi dan Maluku angkanya di atas 75%.
- Skenario "gangguan di perairan Batam-Singapura" memutus **22 kabel** sekaligus dan menyisakan **2 dari 23** pintu keluar internasional; 13 landing station gelap total.
- Skenario "semua kabel ke Singapura" tidak membuat Indonesia terputus total berkat Malaysia dan SEA-US, tetapi itu dengan asumsi kapasitas tidak terbatas, yang jelas tidak benar.
- Gelombang pembangunan 2018–2019 adalah Palapa Ring; gelombang 2025–2029 adalah kabel trans-Pasifik baru (Bifrost, Echo, Apricot, Hawaiki Nui, APX West) yang mendarat di Jakarta, Batam, dan Manado.

Angka berubah saat data diperbarui; buka aplikasi untuk nilai terkini.

## Struktur repo

```
cut-the-cable/
├── app.py                    # UI Streamlit (sidebar, tab, peta, grafik)
├── src/
│   ├── jaringan.py           # graf kabel + simulasi putus + ringkasan
│   ├── skenario.py           # cara memilih kabel yang diputus, uji garis vs kotak
│   ├── wilayah.py            # lat/lon → wilayah
│   └── muat_data.py          # baca data/
├── scripts/bangun_data.py    # bangun ulang data/ dari Submarine Cable Map
├── data/                     # kabel.csv, landing_station.csv, kabel_landing.csv, kabel_geo.json, data_center.csv, SUMBER_DATA.md
├── docs/                     # BELAJAR.md, LATIHAN.md, screenshots/
├── tests/                    # pytest: jaringan, skenario, wilayah
└── requirements.txt
```

## Belajar dari proyek ini

- [`docs/BELAJAR.md`](docs/BELAJAR.md): penjelasan langkah demi langkah tentang data kabel, graf, komponen terhubung, uji garis vs persegi, dan cara kode ini disusun.
- [`docs/LATIHAN.md`](docs/LATIHAN.md): latihan bertingkat, dari menambah area laut baru sampai menghitung kabel mana yang paling "mematikan" bila putus.

## Rencana berikutnya

- Bobot kapasitas: beri setiap kabel perkiraan kapasitas (Tbps) dari sumber terbuka agar "pintu keluar" dihitung dalam Tbps, bukan jumlah kabel.
- Pemutusan per segmen: pecah kabel bercabang menjadi segmen antar landing station berdasarkan geometri.
- Kabel paling kritis: hitung otomatis kabel mana yang, bila putus sendirian, paling banyak menggelapkan landing station.
- Pembaruan berkala: GitHub Actions bulanan untuk menjalankan `scripts/bangun_data.py`.

## 📒 Kamus data

Setiap kolom di berkas CSV dan JSON folder `data/` dirangkum otomatis: jenis (angka bulat, angka desimal, tanggal,
boolean, kategori, atau teks), jumlah baris terisi, nilai unik, nilai terkecil dan terbesar, serta beberapa contoh.
Bagian **📒 Kamus data** di tab penjelasan menampilkannya per berkas dan bisa diunduh sebagai Markdown; salinan
yang sudah dibuat tersimpan di [`docs/KAMUS_DATA.md`](docs/KAMUS_DATA.md). Jenisnya ditebak dari isinya, jadi
kolom berisi `ya/tidak` tercatat sebagai boolean dan kolom tanggal berformat ISO 8601 tercatat sebagai tanggal.

Setelah data berubah, perbarui kamusnya:

```bash
python -m src.kamus_data          # tulis ulang docs/KAMUS_DATA.md
python -m src.kamus_data --cek    # pastikan berkas dan kolomnya masih sama (keluar 1 kalau beda)
```

## 🔗 Korelasi dua kolom

Di tab penjelasan ada ekspander **🔗 Korelasi dua kolom**. Pilih satu berkas data lalu satu pasangan kolom angka;
hasilnya diagram pencar dengan garis tren dan dua ukuran sekaligus. **Pearson** mengukur hubungan garis lurus dan mudah
tertarik satu nilai ekstrem, **Spearman** memakai peringkat sehingga lebih tahan. Kalau keduanya jauh berbeda, ringkasannya
mengingatkan untuk melihat grafiknya dulu. Semua pasangan di berkas itu diurutkan dari yang paling erat dan bisa diunduh
sebagai CSV.

Dari terminal:

```bash
python -m src.korelasi                                  # berkas dan kolom contoh
python -m src.korelasi data/kabel.csv   # semua pasangan kolom angka
python -m src.korelasi data/kabel.csv panjang_km n_landing
```

Semua logikanya murni di `src/korelasi.py` dan diuji di `tests/test_korelasi.py`. Hanya baris yang kedua kolomnya terisi
yang dihitung, dan jumlah baris yang dilewati selalu disebut. Korelasi tidak membuktikan sebab-akibat: dua kolom bisa
searah hanya karena sama-sama dipengaruhi hal lain, misalnya waktu atau ukuran.

## 📐 Sebaran & pencilan

Di tab penjelasan ada ekspander **📐 Sebaran & pencilan**. Pilih satu berkas data dan satu kolom angka; ringkasannya
memakai minimum, kuartil 1, median, kuartil 3, dan maksimum, yang tidak mudah tergeser satu nilai ekstrem seperti
rata-rata. Baris yang nilainya di bawah `Q1 - k × IQR` atau di atas `Q3 + k × IQR` (aturan Tukey, `k` = 1,5 untuk
pencilan umum atau 3 untuk pencilan ekstrem) ditandai sebagai pencilan, diurutkan dari yang paling jauh dari median,
dan bisa diunduh sebagai CSV untuk dicek satu per satu. Histogramnya menandai median dan kedua pagar.

Dari terminal:

```bash
python -m src.sebaran                                   # berkas dan kolom contoh
python -m src.sebaran data/kabel.csv panjang_km   # kolom lain di berkas mana pun
python -m src.sebaran data/kabel.csv panjang_km --pengali 3
```

Semua logikanya murni di `src/sebaran.py` dan diuji di `tests/test_sebaran.py`. Kuartil dihitung dengan interpolasi
linear seperti bawaan pandas, nilai yang tepat di pagar tidak dihitung sebagai pencilan, dan sel yang kosong atau bukan
angka tidak ikut dihitung tetapi jumlahnya selalu disebut di ringkasan. Pencilan bukan berarti salah: bisa salah ketik,
kejadian luar biasa, atau memang begitu datanya.

## 🧮 Tabel silang

Di tab penjelasan ada ekspander **🧮 Tabel silang**. Pilih satu berkas data lalu dua kolom kategori, satu untuk baris
dan satu untuk kolom; tiap sel berisi jumlah baris, total, atau rata-rata satu kolom angka untuk pasangan kategori itu.
Kolom tanggal ikut ditawarkan sebagai sumbu tahun. Paling banyak 6, 12, atau 25 kategori per sumbu yang dipertahankan;
sisanya dilipat menjadi satu baris atau kolom "lainnya" supaya jumlah di tepi tabel tetap utuh. Angkanya bisa dibaca
sebagai persen dari total, per baris, atau per kolom, digambar sebagai peta panas, dan diunduh sebagai CSV.

Dari terminal:

```bash
python -m src.tabel_silang                      # berkas contoh dengan pasangan kolom contoh
python -m src.tabel_silang data/kabel.csv pemasok kategori  # jumlah baris per pasangan kategori
python -m src.tabel_silang data/kabel.csv pemasok kategori total panjang_km
python -m src.tabel_silang data/kabel.csv pemasok kategori --persen baris
```

Semua logikanya murni di `src/tabel_silang.py` dan diuji di `tests/test_tabel_silang.py`. Sumbu kategori memakai
aturan yang sama dengan 🏆 Klasemen, ditambah kolom angka bulat dengan sedikit nilai berbeda (tahun, kuartal). Sumbu
angka diurutkan menaik dan yang dilipat adalah nilai-nilai paling awal; sumbu lain diurutkan dari jumlah terbesar.
Baris yang salah satu kategorinya kosong tidak dihitung, tetapi jumlahnya selalu disebut di ringkasan.

## 🎛️ Saring tabel per kolom

Di tab penjelasan ada ekspander **🎛️ Saring tabel per kolom**. Pilih satu berkas data lalu kolom yang ingin disaring:
kolom angka disaring dengan penggeser rentang, kolom kategori dengan daftar nilai, dan kolom teks dengan potongan kata.
Semua syarat berlaku sekaligus, jumlah baris yang lolos selalu dilaporkan (juga kalau nol), dan hasilnya bisa diunduh
sebagai CSV lengkap walau layar hanya menampilkan 200 baris pertama.

Dari terminal, syarat ditulis sebagai teks pendek: `kolom=a..b` (rentang angka), `kolom=a|b` (salah satu nilai), dan
`kolom~kata` (mengandung potongan teks):

```bash
python -m src.penyaring                 # berkas contoh dengan syarat contoh
python -m src.penyaring data/kabel.csv  # tanpa syarat: jenis dan isi tiap kolom
python -m src.penyaring data/kabel.csv "status=aktif" "panjang_km=1000..50000"
```

Semua logikanya murni di `src/penyaring.py` dan diuji di `tests/test_penyaring.py`. Jenis kolom dikenali dari isinya
(angka kalau 80 % selnya terbaca sebagai angka, kategori kalau nilai berbedanya 30 atau kurang, selebihnya teks), sel
kosong tidak pernah lolos syarat, dan pencocokan teks tidak peka huruf besar maupun aksen, sama seperti pencarian
global.

## ⚖️ Konsentrasi

Di tab penjelasan ada ekspander **⚖️ Konsentrasi**. Klasemen menunjukkan siapa yang terbesar, bagian ini menjawab
seberapa besar kendalinya: berapa kategori yang cukup untuk mencapai 80 % dari total (targetnya bisa diganti 50 atau 90 %),
lengkap dengan diagram Pareto dan unduh CSV. Sebarannya dirangkum dengan indeks Herfindahl-Hirschman (HHI), yaitu jumlah
kuadrat pangsa, dari mendekati 0 (tersebar) sampai 10.000 (semuanya milik satu kategori).

Dari terminal:

```bash
python -m src.konsentrasi                                # berkas dan ukuran bawaan
python -m src.konsentrasi data/kabel.csv kategori   # menurut jumlah baris
python -m src.konsentrasi data/kabel.csv --target 50
```

Semua logikanya murni di `src/konsentrasi.py` dan diuji di `tests/test_konsentrasi.py`. Sebutan "tersebar" (di bawah
1.000), "cukup terpusat", dan "terpusat" (1.800 ke atas) mengikuti patokan pedoman merger Amerika Serikat edisi 2023,
jadi untuk data selain pasar anggap sebagai gambaran kasar. Angkanya hanya menggambarkan isi berkas data di repo ini:
kategori yang tidak tercatat tentu tidak ikut terhitung.

## 🏆 Klasemen

Di tab penjelasan ada ekspander **🏆 Klasemen**. Pilih satu berkas data, kolom kategorinya (misalnya negara atau
provinsi), dan ukurannya: total, rata-rata, atau maksimum satu kolom angka, atau sekadar jumlah baris. Kategori lalu
diurutkan dari yang terbesar (atau terkecil) dalam grafik batang dan tabel, lengkap dengan pangsanya terhadap total;
kategori di luar daftar dilipat menjadi satu baris supaya totalnya tetap utuh.
Bawaannya `kategori` menurut total `panjang_km` pada `kabel.csv`, sepuluh teratas.

Dari terminal:

```bash
python -m src.klasemen                       # berkas contoh, kategori dan ukuran bawaan, 10 teratas
python -m src.klasemen data/kabel.csv kategori "jumlah baris" - 5 terbawah
```

Semua logikanya murni di `src/klasemen.py` dan diuji di `tests/test_klasemen.py`. Kolom kategori dikenali dari isinya
(teks dengan 2–500 nilai berbeda; tautan, pengenal, dan keterangan panjang dilewati), peringkat memakai aturan
kompetisi (nilai sama berbagi posisi dan posisi berikutnya dilompati), dan baris tanpa kategori dihitung lalu
dilaporkan, bukan dibuang diam-diam.

## 📈 Tren per periode

Di tab penjelasan ada ekspander **📈 Tren per periode**. Membandingkan dua periode bisa menyesatkan kalau salah satunya
kebetulan ekstrem, jadi bagian ini menampilkan seluruh perjalanannya: total, rata-rata, atau jumlah baris untuk setiap
tahun, bulan, minggu, hari, atau jam, lengkap dengan rata-rata bergerak dan unduh CSV. Datanya bisa dipersempit ke satu
kelompok saja. Bawaannya total `panjang_km` per tahun pada `kabel.csv`.

Dari terminal:

```bash
python -m src.tren_periode                     # berkas dan ukuran bawaan
python -m src.tren_periode data/kabel.csv tahun_rfs --ukuran "jumlah baris" --jendela 5
python -m src.tren_periode data/kabel.csv --hanya "kategori=domestik"
```

Semua logikanya murni di `src/tren_periode.py` dan diuji di `tests/test_tren_periode.py`. Periode tanpa baris tetap
ditampilkan: nilainya 0 untuk total dan jumlah baris, kosong untuk rata-rata. Kalau data periode terakhir belum sampai
ujung periodenya, periode itu digambar pucat dan tidak ikut dibandingkan, supaya tahun yang baru berjalan tidak terbaca
sebagai penurunan. Untuk kolom yang hanya berisi tahun, penuh tidaknya tahun terakhir tidak bisa diketahui dari datanya.

## 📆 Bandingkan dua periode

Di tab penjelasan ada ekspander **📆 Bandingkan dua periode**. Pilih satu berkas data, kolom waktunya, dan satuan
periode (tahun, bulan, minggu, hari, atau jam), lalu dua periode ditampilkan berdampingan: jumlah baris serta total
dan rata-rata tiap kolom angka, dengan selisih dan persentase perubahannya. Bawaannya dua periode terakhir yang ada
datanya, misalnya `2029` dan `2030` pada `kabel.csv`.

Dari terminal:

```bash
python -m src.dua_periode                      # berkas contoh, dua periode terakhir
python -m src.dua_periode data/kabel.csv tahun_rfs tahun 2029 2030
```

Semua logikanya murni di `src/dua_periode.py` dan diuji di `tests/test_dua_periode.py`. Kolom waktu dikenali dari
isinya (tanggal ISO, tahun, atau stempel waktu Unix), kolom pengenal seperti id, kode, IMO, dan MMSI serta koordinat
sengaja tidak dijumlahkan, dan periode yang kosong tidak ditawarkan supaya perbandingannya selalu punya isi.

## 🔍 Cari di semua data

Pertanyaan yang paling sering muncul saat membuka folder `data/` adalah "kata ini ada di berkas mana?". Bagian
**🔍 Cari di semua data** di tab penjelasan menjawabnya dengan satu kotak: ketik kata atau angka (minimal 2
karakter), lalu semua berkas CSV dan JSON di `data/` diperiksa sekaligus tanpa peka huruf besar maupun aksen.
Hasilnya berupa tabel berkas yang cocok (jumlah baris cocok, total baris, kolom tempat kata itu muncul) dan
beberapa contoh baris dengan kata kuncinya ditebalkan.

Logikanya ada di `src/pencarian.py` dan bisa dipakai langsung dari Python:

```python
from src import pencarian

for cocokan in pencarian.cari_di_data("Jakarta"):
    print(cocokan.berkas, cocokan.baris_cocok, cocokan.nama_kolom)
```

## 🔄 Apa yang berubah sejak cuplikan terakhir

Berkas di `data/` bisa berubah tanpa terasa, apalagi yang diperbarui otomatis. `data/cuplikan_data.json`
menyimpan cuplikan setiap berkas data pada satu titik waktu: jumlah baris, daftar kolom, ukuran, dan sidik
SHA-256 isinya. Bagian **🔄 Apa yang berubah sejak cuplikan terakhir** di tab penjelasan membandingkan data
yang sedang dipakai aplikasi dengan cuplikan itu, lalu menandai berkas yang baru, hilang, bertambah atau
berkurang baris, dan kolom yang berubah.

Setelah data baru diperiksa, perbarui cuplikannya:

```bash
python -m src.cuplikan          # tulis cuplikan baru
python -m src.cuplikan --cek    # hanya tampilkan perbedaan (keluar 1 kalau ada yang berubah)
```

## 🧩 Gabung dua berkas

Data di folder `data/` terpecah ke beberapa berkas yang saling merujuk lewat kode. Bagian **🧩 Gabung dua berkas**
menambahkan kolom dari satu berkas ke berkas lain. Contoh bawaannya melengkapi setiap pendaratan kabel dengan nama,
kota, dan koordinat landing station-nya. Pasangan kolom yang cocok dicari dari isinya, dan hasilnya bisa diunduh
sebagai CSV.

Dari terminal:

```bash
python -m src.gabung_berkas data/kabel_landing.csv data/landing_station.csv
python -m src.gabung_berkas data/kabel_landing.csv data/kabel.csv --kunci id_kabel=id --irisan --keluar gabungan.csv
```

Perintah pertama hanya menampilkan ringkasannya:

```text
kabel_landing.csv + landing_station.csv lewat id_landing = id
684 dari 684 baris mendapat pasangan (100,0 %).
```

Ringkasannya selalu menyebutkan baris yang tidak mendapat pasangan dan baris yang berlipat karena kuncinya berulang,
dua hal yang mudah terlewat saat menggabungkan di spreadsheet. Kunci kosong tidak pernah dianggap cocok. Logikanya ada
di `src/gabung_berkas.py` dan diuji di `tests/test_gabung_berkas.py`.

## 🖨️ Halaman cetak

Mencetak aplikasinya langsung dari peramban ikut membawa menu dan tombol. Bagian **🖨️ Halaman cetak** menyusun satu
berkas data menjadi halaman A4 yang bersih: ringkasan setiap kolom, tabel dengan judul kolom yang berulang di setiap
lembar, dan sumber datanya. Kolom dan jumlah barisnya bisa dipilih, dan kertasnya otomatis mendatar untuk tabel lebar.
Unduh berkas `.html`-nya, buka di peramban, lalu cetak atau simpan sebagai PDF.

Dari terminal:

```bash
python -m src.halaman_cetak data/kabel.csv
python -m src.halaman_cetak data/kabel.csv --kolom "id,nama,kategori" --baris 50 --keluar cetak.html
```

Kalau hanya sebagian baris atau kolom yang dicetak, halamannya menyebutkan berapa dari keseluruhannya. Logikanya ada di
`src/halaman_cetak.py` dan diuji di `tests/test_halaman_cetak.py`.

## 📗 Ekspor ke Excel

Lebih nyaman mengolah angka di spreadsheet? Bagian **📗 Ekspor ke Excel** di aplikasi menyediakan satu buku kerja
`.xlsx` berisi semua berkas tabel di `data/`: lembar **Daftar isi** di depan (nama lembar, berkas asal, jumlah baris
dan kolom, lengkap dengan tautan ke tiap lembar), lalu satu lembar per berkas dengan baris judul yang dibekukan dan
lebar kolom yang disesuaikan. Isi JSON bersarang ditulis sebagai teks, dan tabel yang melebihi batas baris Excel
dipotong dengan catatan di daftar isi. Isi yang sama selalu menghasilkan berkas yang sama persis.

Buku kerja yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.ekspor_excel                       # tulis cut-the-cable-semua-tabel.xlsx
python -m src.ekspor_excel --cek cut-the-cable-semua-tabel.xlsx   # cocokkan isi lembar dengan data/ saat ini
```

## 📦 Paket data lengkap

Ingin mengolah ulang angkanya sendiri? Bagian **📦 Paket data lengkap** di aplikasi menyediakan satu ZIP berisi
semua berkas di `data/`, ditambah `docs/KAMUS_DATA.md`, `data/SUMBER_DATA.md`, `CITATION.cff`, dan `LICENSE`.
Di dalamnya ada `BACA_DULU.txt` dan `MANIFEST.csv` yang mencatat jumlah baris, ukuran, dan sidik SHA-256 setiap
berkas. Isi yang sama selalu menghasilkan ZIP yang sama persis, jadi dua unduhan mudah dibandingkan.

Paket yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.paket_data                     # tulis cut-the-cable-paket-data.zip
python -m src.paket_data --cek cut-the-cable-paket-data.zip   # cocokkan isi ZIP dengan MANIFEST.csv
```

## 📚 Cara mengutip

Kalau angka, grafik, atau kode dari proyek ini kamu pakai di tulisan, presentasi, atau laporan, kutip seperti ini (gaya APA):

> Avalon2222. (2026). Cut the Cable [Perangkat lunak]. GitHub. https://github.com/Avalon2222/cut-the-cable. Aplikasi web: https://cut-the-cable.streamlit.app.

Versi BibTeX, kutipan untuk setiap sumber data, dan tombol unduh `.bib` ada di aplikasi, bagian **📚 Cara mengutip** (satu tempat dengan glosarium). GitHub juga membaca [`CITATION.cff`](CITATION.cff), jadi tombol **Cite this repository** di sidebar repo langsung memberi format APA dan BibTeX.

Yang paling penting tetap sumber aslinya. Sebutkan juga:

- [Submarine Cable Map](https://www.submarinecablemap.com/), TeleGeography. Lisensi: CC BY-NC-SA 3.0
- [Dashboard Dampak Data Center Indonesia](https://github.com/Avalon2222/dc-impact-dashboard), Avalon2222. Lisensi: MIT

## 🔢 Format angka ringkas

Angka besar lebih enak dibaca dalam bentuk ringkas. Modul `src/angka_singkat.py` menyediakan helper kecil
yang bisa dipakai di mana saja:

| Fungsi | Contoh | Hasil |
|---|---|---|
| `singkat(nilai)` | `singkat(2_500_000)` | `2,5 jt` |
| `ribuan(nilai, desimal)` | `ribuan(1234.5, 2)` | `1.234,50` |
| `persen_dari(bagian, total)` | `persen_dari(25, 200)` | `12,5%` |
| `format_tabel(df)` | semua kolom angka | teks siap tampil |

Satuan yang dipakai: `rb` (ribu), `jt` (juta), `M` (miliar), `T` (triliun). Nilai kosong ditampilkan sebagai `–`.
Coba langsung dari terminal:

```bash
python -m src.angka_singkat 1234567
# 1,2 jt	1.234.567
```

## Lisensi

Kode: MIT. Data kabel mengikuti lisensi Submarine Cable Map (CC BY-NC-SA 3.0); lihat `data/SUMBER_DATA.md`.
