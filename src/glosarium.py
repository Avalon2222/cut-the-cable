"""Glosarium istilah kabel internet bawah laut.

APA: daftar istilah yang sering muncul di aplikasi beserta penjelasan singkatnya, plus pencarian yang
tidak peka huruf besar dan aksen. MENGAPA: banyak singkatan teknis di grafik dan tabel; pembaca baru
bisa langsung mencari artinya tanpa meninggalkan aplikasi.
"""
from __future__ import annotations

import unicodedata
from collections.abc import Mapping

GLOSARIUM: dict[str, str] = {
    'Kabel bawah laut': (
        'Kabel serat optik di dasar laut yang membawa sebagian besar lalu lintas internet antarnegara.'
    ),
    'Landing station': (
        'Stasiun di pantai tempat kabel bawah laut naik ke darat dan tersambung ke jaringan lokal.'
    ),
    'Gateway': (
        'Titik keluar sebuah negara ke internet internasional lewat kabel bawah laut.'
    ),
    'Redundansi': (
        'Jalur cadangan. Negara dengan banyak kabel ke banyak arah lebih tahan jika satu kabel putus.'
    ),
    'Single point of failure': (
        'Satu komponen yang jika rusak memutus seluruh layanan karena tidak ada cadangan.'
    ),
    'Graf': (
        'Model jaringan berupa simpul (landing station, negara) dan sisi (kabel) yang dipakai untuk simulasi pemutusan.'
    ),
    'Komponen terhubung': (
        'Kelompok simpul yang masih saling terhubung setelah kabel diputus.'
    ),
    'Skenario putus': (
        'Simulasi kabel tertentu, landing station, atau area laut yang rusak, lalu dihitung dampaknya.'
    ),
    'Area laut': (
        'Kotak wilayah perairan; semua kabel yang melewatinya dianggap putus dalam skenario.'
    ),
    'Data center': (
        'Fasilitas server yang bergantung pada kabel bawah laut untuk tersambung ke luar negeri.'
    ),
    'Radius darat': (
        'Jarak maksimum dari landing station ke data center agar dianggap terdampak.'
    ),
    'TeleGeography': (
        'Perusahaan riset telekomunikasi yang memelihara peta kabel bawah laut publik.'
    ),
}


def normalkan(teks: str) -> str:
    """Huruf kecil, tanpa aksen, spasi dirapikan: "  Café " -> "cafe"."""
    teks = unicodedata.normalize("NFKD", str(teks or ""))
    teks = "".join(c for c in teks if not unicodedata.combining(c))
    return " ".join(teks.casefold().split())


def cari_istilah(kueri: str, glosarium: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    """Istilah yang cocok dengan kueri, sebagai daftar (istilah, penjelasan).

    Cocok di nama istilah didahulukan, lalu cocok di penjelasan; masing-masing urut abjad.
    Kueri kosong mengembalikan seluruh glosarium dalam urutan abjad.
    """
    glosarium = GLOSARIUM if glosarium is None else glosarium
    urut = sorted(glosarium.items(), key=lambda kv: normalkan(kv[0]))
    k = normalkan(kueri)
    if not k:
        return urut
    di_nama = [kv for kv in urut if k in normalkan(kv[0])]
    di_arti = [kv for kv in urut if k not in normalkan(kv[0]) and k in normalkan(kv[1])]
    return di_nama + di_arti
