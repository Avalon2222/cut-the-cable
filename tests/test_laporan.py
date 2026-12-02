"""Tes src/laporan.py: cek kualitas, laporan Markdown, teks bagikan."""
import pandas as pd

from src import laporan
from src.muat_data import Data
from tests.test_jaringan import buat_data_mainan


def _idx(hasil: pd.DataFrame) -> pd.DataFrame:
    return hasil.set_index("pemeriksaan")


def test_cek_kualitas_data_mainan_bersih():
    hasil = _idx(laporan.cek_kualitas(buat_data_mainan()))
    assert hasil.loc["Jumlah kabel", "nilai"] == "8"
    assert hasil.loc["Jumlah landing station", "nilai"] == "9"
    assert (hasil["status"] == "ok").all(), hasil[hasil["status"] != "ok"]


def test_cek_kualitas_menangkap_masalah():
    data = buat_data_mainan()
    kabel, landing, relasi = data.kabel.copy(), data.landing.copy(), data.relasi.copy()
    kabel.loc[1, "id"] = "int-1"           # id ganda; relasi int-2 jadi menggantung
    kabel.loc[2, "kategori"] = "antariksa"
    kabel.loc[3, "status"] = "mati"
    kabel.loc[4, "tahun_rfs"] = 1950
    landing.loc[0, "lat"] = 95.0
    relasi.loc[0, "id_landing"] = "tidak-ada"
    relasi = relasi.drop(relasi.index[-1])  # dom-4 kehilangan landing Mentawai
    rusak = Data(kabel=kabel, landing=landing, relasi=relasi, geo=data.geo, meta=data.meta)
    hasil = _idx(laporan.cek_kualitas(rusak))
    assert hasil.loc["ID kabel ganda", "nilai"] == "1"
    assert hasil.loc["Kategori kabel tidak dikenal", "nilai"] == "1"
    assert hasil.loc["Status kabel tidak dikenal", "nilai"] == "1"
    assert hasil.loc["Tahun RFS di luar 1980–2040", "nilai"] == "1"
    assert hasil.loc["Koordinat landing kosong atau di luar jangkauan", "status"] == "perhatian"
    assert hasil.loc["Relasi ke kabel/landing yang tidak ada", "nilai"] == "3"  # int-2 (2 relasi) + landing palsu
    assert hasil.loc["Kabel Indonesia dengan kurang dari 2 landing", "status"] == "perhatian"


def test_cek_kualitas_kosong():
    data = buat_data_mainan()
    kosong = Data(kabel=data.kabel.iloc[0:0], landing=data.landing, relasi=data.relasi.iloc[0:0], geo=data.geo, meta=data.meta)
    hasil = laporan.cek_kualitas(kosong)
    assert len(hasil) == 2 and hasil.iloc[0]["status"] == "perhatian"


def test_laporan_markdown_lengkap():
    teks = laporan.laporan_markdown(buat_data_mainan(), 2026)
    assert teks.startswith("# Cut the Cable: kabel laut Indonesia")
    assert "Kabel aktif yang mendarat di Indonesia: **6** (domestik 4, internasional 2)" in teks
    assert "Kabel rencana: **1**; landing station Indonesia: **7**" in teks
    assert "## Gerbang luar negeri" in teks and "| Singapore | 2 |" in teks
    assert "## Kabel paling kritis" in teks and "| Padang-Mentawai | domestik | 2 | 2 |" in teks


def test_laporan_markdown_tanpa_kabel_aktif():
    data = buat_data_mainan()
    kabel = data.kabel.assign(status="rencana")
    kosong = Data(kabel=kabel, landing=data.landing, relasi=data.relasi, geo=data.geo, meta=data.meta)
    assert "Tidak ada kabel aktif" in laporan.laporan_markdown(kosong, 2026)


def test_teks_bagikan_lengkap_dan_dipotong():
    teks = laporan.teks_bagikan(buat_data_mainan(), 2026)
    assert teks.startswith("Cut the Cable: 6 kabel laut aktif mendarat di Indonesia (2 internasional), 1 lagi direncanakan.")
    assert "Gerbang utama ke dunia: Singapore (2 kabel)." in teks
    assert teks.endswith("#kabellaut #infrastruktur") and len(teks) <= 280
    pendek = laporan.teks_bagikan(buat_data_mainan(), 2026, batas=40)
    assert len(pendek) <= 40 and pendek.endswith("…")


def test_teks_bagikan_tanpa_kabel_aktif():
    data = buat_data_mainan()
    kosong = Data(kabel=data.kabel.assign(status="rencana"), landing=data.landing, relasi=data.relasi, geo=data.geo, meta=data.meta)
    assert "tidak ada kabel aktif" in laporan.teks_bagikan(kosong, 2026)
