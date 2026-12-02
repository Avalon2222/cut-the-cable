"""Laporan dan pemeriksaan kualitas data kabel laut.

Fungsi murni (tanpa Streamlit) supaya mudah diuji: memeriksa konsistensi tabel kabel, landing station, dan relasi
di antara keduanya; menyusun laporan Markdown; dan membuat teks ringkas yang siap dibagikan.
"""
from __future__ import annotations

import pandas as pd

from src import jaringan
from src.muat_data import Data

KATEGORI_SAH = {"domestik", "internasional", "transit"}
STATUS_SAH = {"aktif", "rencana"}


def cek_kualitas(data: Data) -> pd.DataFrame:
    """Pemeriksaan kualitas kabel, landing station, dan relasi: kolom pemeriksaan, nilai, status ("ok" / "perhatian")."""
    baris: list[tuple[str, str, str]] = []

    def catat(nama: str, nilai: int | float | str, bermasalah: bool) -> None:
        baris.append((nama, str(nilai), "perhatian" if bermasalah else "ok"))

    kabel, landing, relasi = data.kabel, data.landing, data.relasi
    catat("Jumlah kabel", len(kabel), len(kabel) == 0)
    catat("Jumlah landing station", len(landing), len(landing) == 0)
    if kabel.empty or landing.empty:
        return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])

    catat("ID kabel ganda", int(kabel["id"].duplicated().sum()), bool(kabel["id"].duplicated().any()))
    catat("ID landing ganda", int(landing["id"].duplicated().sum()), bool(landing["id"].duplicated().any()))

    kategori_asing = int((~kabel["kategori"].isin(KATEGORI_SAH)).sum())
    catat("Kategori kabel tidak dikenal", kategori_asing, kategori_asing > 0)
    status_asing = int((~kabel["status"].isin(STATUS_SAH)).sum())
    catat("Status kabel tidak dikenal", status_asing, status_asing > 0)

    tahun = pd.to_numeric(kabel["tahun_rfs"], errors="coerce")
    tahun_aneh = int(((tahun < 1980) | (tahun > 2040)).sum())
    catat("Tahun RFS di luar 1980–2040", tahun_aneh, tahun_aneh > 0)

    lat = pd.to_numeric(landing["lat"], errors="coerce")
    lon = pd.to_numeric(landing["lon"], errors="coerce")
    koordinat_aneh = int((lat.isna() | lon.isna() | (lat.abs() > 90) | (lon.abs() > 180)).sum())
    catat("Koordinat landing kosong atau di luar jangkauan", koordinat_aneh, koordinat_aneh > 0)

    menggantung = int((~relasi["id_kabel"].isin(set(kabel["id"])) | ~relasi["id_landing"].isin(set(landing["id"]))).sum())
    catat("Relasi ke kabel/landing yang tidak ada", menggantung, menggantung > 0)

    per_kabel = relasi.groupby("id_kabel")["id_landing"].nunique()
    kabel_idn = kabel[kabel["kategori"].isin(["domestik", "internasional"])]
    kurang = int((per_kabel.reindex(kabel_idn["id"]).fillna(0) < 2).sum())
    catat("Kabel Indonesia dengan kurang dari 2 landing", kurang, kurang > 0)

    return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])


def laporan_markdown(data: Data, tahun_acuan: int, n_teratas: int = 5) -> str:
    """Laporan Markdown: angka utama jaringan, gerbang luar negeri, kabel paling kritis, dan pemilik teratas."""
    kabel_idn = data.kabel[data.kabel["kategori"].isin(["domestik", "internasional"])]
    aktif = kabel_idn[kabel_idn["status"] == "aktif"]
    baris = ["# Cut the Cable: kabel laut Indonesia", ""]
    if aktif.empty:
        baris.append("_Tidak ada kabel aktif di data._")
        return "\n".join(baris)
    landing_idn = data.landing[data.landing["negara"] == "Indonesia"]
    baris += [
        f"- Kabel aktif yang mendarat di Indonesia: **{len(aktif)}** "
        f"(domestik {int((aktif['kategori'] == 'domestik').sum())}, internasional {int((aktif['kategori'] == 'internasional').sum())})",
        f"- Kabel rencana: **{int((kabel_idn['status'] == 'rencana').sum())}**; landing station Indonesia: **{len(landing_idn)}**",
    ]
    for kalimat in jaringan.temuan_cepat(data, tahun_acuan):
        baris.append(f"- {kalimat}")
    gerbang = jaringan.gateway_luar_negeri(data).head(n_teratas)
    if not gerbang.empty:
        baris += ["", "## Gerbang luar negeri", "", "| Negara | Kabel |", "|---|---|"]
        baris += [f"| {g.negara} | {int(g.n_kabel)} |" for g in gerbang.itertuples()]
    kritis = jaringan.kabel_kritis(data, teratas=n_teratas)
    if not kritis.empty:
        baris += ["", "## Kabel paling kritis (jika hanya kabel itu yang putus)", "", "| Kabel | Kategori | Landing terputus | Gelap total |", "|---|---|---|---|"]
        baris += [f"| {k.nama} | {k.kategori} | {int(k.terputus)} | {int(k.gelap_total)} |" for k in kritis.itertuples()]
    pemilik = jaringan.pemilik_teratas(data, teratas=n_teratas)
    if not pemilik.empty:
        baris += ["", "## Pemilik teratas", "", "| Pemilik | Kabel | Domestik | Internasional |", "|---|---|---|---|"]
        baris += [f"| {p.pemilik} | {int(p.kabel)} | {int(p.domestik)} | {int(p.internasional)} |" for p in pemilik.itertuples()]
    baris += ["", "_Sumber: TeleGeography Submarine Cable Map (CC BY-NC-SA 3.0); diolah di Cut the Cable._"]
    return "\n".join(baris)


def teks_bagikan(data: Data, tahun_acuan: int, batas: int = 280) -> str:
    """Satu paragraf pendek (maks. `batas` karakter) yang merangkum jaringan kabel, siap ditempel ke media sosial."""
    kabel_idn = data.kabel[data.kabel["kategori"].isin(["domestik", "internasional"])]
    aktif = kabel_idn[kabel_idn["status"] == "aktif"]
    if aktif.empty:
        return "Cut the Cable: tidak ada kabel aktif di data."
    gerbang = jaringan.gateway_luar_negeri(data)
    teks = (
        f"Cut the Cable: {len(aktif)} kabel laut aktif mendarat di Indonesia "
        f"({int((aktif['kategori'] == 'internasional').sum())} internasional), "
        f"{int((kabel_idn['status'] == 'rencana').sum())} lagi direncanakan."
    )
    if not gerbang.empty:
        teks += f" Gerbang utama ke dunia: {gerbang.iloc[0]['negara']} ({int(gerbang.iloc[0]['n_kabel'])} kabel)."
    teks += " #kabellaut #infrastruktur"
    if len(teks) > batas:
        teks = teks[: batas - 1].rstrip() + "…"
    return teks
