"""
app.py - Cut the Cable
======================
Jalankan dengan:   streamlit run app.py

Alur besar file ini (baca dari atas ke bawah):
  1. Import library + konfigurasi halaman
  2. Muat data kabel, landing station, geometri (src/muat_data.py; snapshot di data/)
  3. Sidebar: lapisan peta, parameter model, learning mode
  4. Ringkasan angka
  5. Tab: peta -> simulasi kabel putus -> gateway dunia -> landing station -> data -> cara kerja

Logika yang bisa diuji ada di src/ (graf jaringan, skenario, wilayah); file ini hanya menyusun UI.
Setiap bagian diberi komentar "APA" dan "MENGAPA". Penjelasan istilah ada di docs/BELAJAR.md.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import (
    aksesibel, cuplikan, dua_periode, ekspor_excel, gabung_berkas, glosarium, halaman_cetak, jaringan,
    kamus_data, kesegaran, klasemen, konsentrasi, korelasi, laporan, muat_data, mulai_cepat, paket_data,
    panduan, pencarian, penyaring, sebaran, sitasi, skenario, tabel_silang, tautan, tren_periode, wilayah,
)
from src.jaringan import PENJELASAN_STATUS, STATUS, WARNA_STATUS
from src.muat_data import LABEL_KATEGORI
from src.skenario import AREA_PRESET, Kotak

# ----------------------------------------------------------------------------
# 0. KONFIGURASI HALAMAN
# ----------------------------------------------------------------------------
st.set_page_config(page_title="Cut the Cable", page_icon="✂️", layout="wide")

TEMPLATE = "plotly_dark"
WARNA_KATEGORI = {"internasional": "#22d3ee", "domestik": "#f59e0b", "transit": "#5b6b82"}
WARNA_RENCANA = "#a78bfa"
WARNA_PUTUS = "#ff2d55"
WARNA_LANDING = "#e6edf3"
WARNA_DC = "#ff6b9d"
PUSAT = {"lat": -2.3, "lon": 117.5}
DISCLAIMER = (
    "ℹ️ Data kabel dan landing station berasal dari **Submarine Cable Map (TeleGeography)**, sumber publik yang "
    "dirangkum dari pengumuman operator. Simulasi \"kabel putus\" adalah model sederhana berbasis konektivitas, bukan "
    "kapasitas atau lalu lintas sebenarnya. Proyek ini edukatif dan portofolio pribadi, bukan dokumen resmi."
)


def rapikan(fig: go.Figure, tinggi: int = 420) -> go.Figure:
    """Gaya seragam untuk semua grafik Plotly: latar gelap, grid tipis, legenda di atas."""
    fig.update_layout(
        template=TEMPLATE,
        height=tinggi,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=20, t=70, b=10),
        title=dict(y=0.98, yanchor="top", x=0, xanchor="left", font=dict(size=15)),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None),
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#243044", zeroline=False)
    return fig


def angka(n) -> str:
    """1234 -> '1.234' (format Indonesia)."""
    return f"{int(n):,}".replace(",", ".")


# ----------------------------------------------------------------------------
# 1. MUAT DATA (snapshot di data/, tidak perlu internet)
# ----------------------------------------------------------------------------
@st.cache_resource(show_spinner="Memuat data kabel...")
def muat():
    return muat_data.muat_semua(), muat_data.muat_data_center()


data, df_dc = muat()


@st.cache_data(show_spinner="Memuat semua berkas data…")
def muat_tabel_pencarian():
    """Semua berkas tabel di data/ sebagai teks, dimuat sekali untuk kotak 🔍 Cari di semua data."""
    return pencarian.muat_semua()


@st.cache_data(show_spinner="Memuat berkas data berwaktu…")
def muat_tabel_periode():
    """Berkas data yang punya kolom waktu, dimuat sekali untuk 📆 Bandingkan dua periode dan 📈 Tren per periode."""
    return dua_periode.muat_berkas_waktu()

@st.cache_data(show_spinner="Memuat berkas data berkategori…")
def muat_tabel_klasemen():
    """Berkas data yang punya kolom kategori, dimuat sekali untuk 🏆 Klasemen."""
    return klasemen.muat_berkas_kategori()


@st.cache_data(show_spinner="Memuat berkas data untuk disaring…")
def muat_tabel_penyaring():
    """Berkas data yang punya kolom yang bisa disaring, dimuat sekali untuk 🎛️ Saring tabel per kolom."""
    return penyaring.muat_berkas_tabel()

@st.cache_data(show_spinner="Memuat berkas data untuk tabel silang…")
def muat_tabel_silang():
    """Berkas data yang punya minimal dua sumbu kategori, dimuat sekali untuk 🧮 Tabel silang."""
    return tabel_silang.muat_berkas_silang()


@st.cache_data(show_spinner="Memuat berkas data untuk korelasi…")
def muat_tabel_korelasi():
    """Berkas data yang punya pasangan kolom angka, dimuat sekali untuk 🔗 Korelasi dua kolom."""
    return korelasi.muat_berkas_korelasi()


@st.cache_data(show_spinner="Memuat berkas data untuk sebaran…")
def muat_tabel_sebaran():
    """Berkas data yang punya kolom angka, dimuat sekali untuk 📐 Sebaran & pencilan."""
    return sebaran.muat_berkas_sebaran()


@st.cache_data(show_spinner="Menyiapkan paket data…")
def muat_paket_data(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + ZIP paket data; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    isi = paket_data.daftar_isi()
    return isi, paket_data.buat_zip(isi)


@st.cache_data(show_spinner="Memuat berkas data…")
def muat_tabel_cetak(tanda: tuple) -> dict[str, pd.DataFrame]:
    """Semua berkas tabel di data/ untuk 🖨️ Halaman cetak dan 🧩 Gabung; ``tanda`` berubah begitu isi foldernya berubah."""
    return ekspor_excel.muat_tabel_semua()


@st.cache_data(show_spinner="Mencari kolom yang cocok…", max_entries=50)
def saran_kunci_gabung(tanda: tuple, utama: str, pelengkap: str) -> list:
    """Pasangan kolom yang isinya cocok di dua berkas, untuk 🧩 Gabung dua berkas."""
    tabel = muat_tabel_cetak(tanda)
    return gabung_berkas.saran_kunci(tabel[utama], tabel[pelengkap])


@st.cache_data(show_spinner="Menggabungkan berkas…", max_entries=10)
def susun_gabungan(tanda: tuple, utama: str, pelengkap: str, kolom_utama: str, kolom_pelengkap: str, cara: str) -> tuple:
    """Hasil gabungan dua berkas beserta CSV-nya, supaya tidak dihitung ulang di setiap klik."""
    tabel = muat_tabel_cetak(tanda)
    hasil = gabung_berkas.gabung(tabel[utama], tabel[pelengkap], kolom_utama, kolom_pelengkap, cara, pelengkap)
    return hasil, gabung_berkas.csv_gabungan(hasil)


@st.cache_data(show_spinner="Menyusun halaman cetak…", max_entries=20)
def susun_halaman_cetak(tanda: tuple, berkas: str, kolom: tuple[str, ...], baris: int, tanggal) -> str:
    """HTML halaman cetak; disimpan supaya ringkasan kolomnya tidak dihitung ulang di setiap klik."""
    return halaman_cetak.buat_html(berkas, muat_tabel_cetak(tanda)[berkas], list(kolom), baris, tanggal)


@st.cache_data(show_spinner="Menyusun buku kerja Excel…")
def muat_ekspor_excel(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + buku kerja Excel semua tabel; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    tabel = ekspor_excel.muat_tabel_semua()
    return ekspor_excel.daftar_isi(tabel), ekspor_excel.buat_excel(tabel)


@st.cache_data(show_spinner="Menyusun kamus data…")
def muat_kamus_data():
    """Ringkasan setiap kolom di semua berkas data, dibuat sekali untuk 📒 Kamus data."""
    return kamus_data.buat_kamus()


@st.cache_data(show_spinner="Mensimulasikan putusnya setiap kabel satu per satu...")
def peringkat_kritis(sertakan_rencana: bool, radius_darat: float):
    return jaringan.kabel_kritis(data, sertakan_rencana, radius_darat, teratas=15)

kabel_idn = data.kabel[data.kabel["kategori"].isin(["domestik", "internasional"])]
kabel_aktif = kabel_idn[kabel_idn["status"] == "aktif"]
nama_kabel = data.kabel.set_index("id")["nama"].to_dict()

# APA: hitung jumlah kabel aktif per landing station sekali di awal, dipakai di banyak tempat.
# MENGAPA: tabel relasi berbentuk panjang (satu baris per pasangan kabel-landing), jadi perlu diagregasi.
rel_aktif = data.relasi[data.relasi["id_kabel"].isin(kabel_aktif["id"])]
per_landing = (
    rel_aktif.merge(kabel_aktif[["id", "nama", "kategori"]], left_on="id_kabel", right_on="id")
    .groupby("id_landing")
    .agg(n_kabel=("id_kabel", "nunique"),
         n_internasional=("kategori", lambda s: int((s == "internasional").sum())),
         daftar_kabel=("nama", lambda s: "; ".join(sorted(s))))
)
# Kolom n_kabel di CSV menghitung semua kabel dunia; di sini dihitung ulang hanya dari kabel yang mendarat di Indonesia.
landing = data.landing.drop(columns=["n_kabel", "n_kabel_aktif"]).join(per_landing, on="id")
landing[["n_kabel", "n_internasional"]] = landing[["n_kabel", "n_internasional"]].fillna(0).astype(int)
landing["daftar_kabel"] = landing["daftar_kabel"].fillna("(hanya kabel rencana)")
landing_idn = landing[landing["negara"] == "Indonesia"].copy()
landing_idn_aktif = landing_idn[landing_idn["n_kabel"] > 0]

gateway = jaringan.gateway_luar_negeri(data)
persen_sg = int(gateway.set_index("negara")["persen"].get("Singapore", 0))
n_int_aktif = int((kabel_aktif["kategori"] == "internasional").sum())

# ----------------------------------------------------------------------------
# 2. SIDEBAR
# ----------------------------------------------------------------------------
with st.sidebar:
    # APA: nilai awal filter bisa datang dari URL, dibaca sekali per sesi. MENGAPA: tautan yang dibagikan
    # membuka tampilan yang sama, dan URL rusak cukup diabaikan.
    if "params_awal" not in st.session_state:
        st.session_state.params_awal = st.query_params.to_dict()
    params_url = st.session_state.params_awal

    st.title("✂️ Cut the Cable")
    st.caption("Peta kabel internet bawah laut Indonesia, dan apa yang terjadi kalau salah satunya putus.")

    st.subheader("Map layers")
    tampil_int = st.checkbox("Kabel internasional", value=True)
    tampil_dom = st.checkbox("Kabel domestik", value=True)
    tampil_transit = st.checkbox("Kabel kawasan (lewat, tidak mendarat)", value=False)
    tampil_rencana = st.checkbox("Kabel rencana / dalam pembangunan", value=False)
    tampil_landing = st.checkbox("Landing station", value=True)
    tampil_dc = st.checkbox("Data center besar", value=tautan.baca_saklar(params_url, "dc", False),
                            help="Lokasi 27 data center besar dari proyek dc-impact-dashboard; relevan karena data center bergantung pada kabel ini.")

    st.subheader("Model")
    radius_darat = st.slider(
        "Radius sambungan darat (km)", 0, 300,
        tautan.baca_angka(params_url, "radius", 0, 300, int(jaringan.RADIUS_DARAT_KM)), step=10,
        help="Dua landing station senegara yang lebih dekat dari jarak ini dianggap tersambung lewat serat optik darat "
             "(misalnya Jakarta-Ancol-Tanjung Pakis atau Batam-Nongsa). 0 = tanpa sambungan darat.",
    )
    sertakan_rencana = st.toggle("Hitung juga kabel rencana", value=tautan.baca_saklar(params_url, "rencana", False),
                                 help="Masukkan kabel yang belum beroperasi ke dalam graf, untuk melihat masa depan.")

    # APA: filter aktif ditulis ke URL. MENGAPA: alamat halaman bisa disalin untuk membagikan tampilan ini;
    # nilai bawaan tidak ditulis supaya tautan tetap pendek.
    nilai_url = {"dc": tampil_dc, "radius": radius_darat, "rencana": sertakan_rencana}
    bawaan_url = {"dc": False, "radius": int(jaringan.RADIUS_DARAT_KM), "rencana": False}
    tautan.terapkan(st.query_params, tautan.buat_params(nilai_url, bawaan_url), list(bawaan_url))
    st.caption("🔗 Filter tersimpan di alamat halaman. Salin URL untuk membagikan tampilan ini.")

    mode_belajar = st.toggle("🎓 Learning mode", value=False, help="Tampilkan penjelasan, rumus, dan potongan kode di setiap bagian.")

    st.subheader("Data")
    st.caption(
        f"Snapshot Submarine Cable Map: **{data.meta.get('dibangun', '-')}**  \n"
        f"{data.meta.get('n_kabel_dunia', '-')} kabel di dunia, {len(kabel_idn)} mendarat di Indonesia."
    )
    st.caption("Perbarui dengan `python scripts/bangun_data.py`. Lihat tab *Data & Sources*.")

kategori_tampil = [k for k, aktif in (("internasional", tampil_int), ("domestik", tampil_dom), ("transit", tampil_transit)) if aktif]

# ----------------------------------------------------------------------------
# 3. JUDUL + ANGKA RINGKASAN
# ----------------------------------------------------------------------------
st.title("✂️ Cut the Cable")
st.markdown(
    "**Cut one cable. Watch who goes dark.** Peta kabel internet bawah laut yang menghubungkan Indonesia ke dunia dan "
    "antar pulau, lengkap dengan simulasi: kalau satu kabel, satu landing station, atau satu area laut bermasalah, "
    "daerah mana yang kehilangan jalur?"
)
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Kabel aktif di Indonesia", angka(len(kabel_aktif)),
          help="Domestik + internasional yang sudah beroperasi; kabel rencana tidak dihitung")
k2.metric("…internasional", angka(n_int_aktif), help="Punya landing station di Indonesia dan di luar negeri")
k3.metric("Landing station", angka(len(landing_idn_aktif)), help="Yang disinggahi minimal satu kabel aktif")
k4.metric("Lewat Singapura", f"{persen_sg}%",
          help="Persentase kabel internasional aktif yang salah satu landing station-nya di Singapura")
k5.metric("Stasiun 1 kabel saja", angka((landing_idn_aktif["n_kabel"] == 1).sum()),
          help="Tanpa cadangan: satu kabel putus, stasiun itu gelap")
st.caption(DISCLAIMER)

# ----------------------------------------------------------------------------
# 4. FUNGSI PETA
# ----------------------------------------------------------------------------
GEO = {f["properties"]["id"]: f for f in data.geo["features"]}


def garis_kabel(ids: list[str]) -> tuple[list, list, list]:
    """Gabungkan geometri beberapa kabel jadi satu deret lon/lat (dipisah None) + teks hover per titik.
    MENGAPA: satu trace per kategori jauh lebih ringan daripada 118 trace terpisah."""
    lon, lat, teks = [], [], []
    for cid in ids:
        f = GEO.get(cid)
        if f is None:
            continue
        nama = f["properties"]["nama"]
        for garis in f["geometry"]["coordinates"]:
            for x, y in garis:
                lon.append(x)
                lat.append(y)
                teks.append(nama)
            lon.append(None)
            lat.append(None)
            teks.append(None)
    return lon, lat, teks


def tambah_garis(fig: go.Figure, ids: list[str], nama: str, warna: str, lebar: float = 1.6, opasitas: float = 0.9,
                 tampil_legenda: bool = True) -> None:
    lon, lat, teks = garis_kabel(ids)
    if not lon:
        return
    fig.add_trace(go.Scattermap(
        lon=lon, lat=lat, mode="lines", name=nama, line=dict(color=warna, width=lebar), opacity=opasitas,
        hovertext=teks, hoverinfo="text", showlegend=tampil_legenda,
    ))


def tambah_landing(fig: go.Figure, df: pd.DataFrame, warna, nama: str, ukuran=None, teks=None) -> None:
    if len(df) == 0:
        return
    if teks is None:
        teks = [
            f"<b>{r.nama}</b><br>{r.n_kabel} kabel aktif ({r.n_internasional} internasional)<br>"
            f"<span style='font-size:11px'>{r.daftar_kabel}</span>"
            for r in df.itertuples()
        ]
    fig.add_trace(go.Scattermap(
        lon=df["lon"], lat=df["lat"], mode="markers", name=nama,
        marker=dict(size=ukuran if ukuran is not None else 7, color=warna, opacity=0.95),
        hovertext=teks, hoverinfo="text",
    ))


def tambah_kotak(fig: go.Figure, kotak: Kotak) -> None:
    lon = [kotak.lon_min, kotak.lon_max, kotak.lon_max, kotak.lon_min, kotak.lon_min]
    lat = [kotak.lat_min, kotak.lat_min, kotak.lat_max, kotak.lat_max, kotak.lat_min]
    fig.add_trace(go.Scattermap(lon=lon, lat=lat, mode="lines", name=f"Area: {kotak.nama}",
                                line=dict(color=WARNA_PUTUS, width=2), hoverinfo="skip"))


def peta_dasar(tinggi: int = 600, zoom: float = 3.6) -> go.Figure:
    fig = go.Figure()
    fig.update_layout(
        map=dict(style="carto-darkmatter", center=PUSAT, zoom=zoom),
        height=tinggi, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", y=0.01, x=0.01, title=None, bgcolor="rgba(7,11,20,0.75)", font=dict(size=12)),
        hoverlabel=dict(bgcolor="#111a2b", font=dict(color="#e6edf3")),
    )
    return fig


def ids_kategori(kategori: str, status: str) -> list[str]:
    k = data.kabel[(data.kabel["kategori"] == kategori) & (data.kabel["status"] == status)]
    return k["id"].tolist()


def peta_jaringan(sorot: str | None = None) -> go.Figure:
    """Peta utama: kabel per kategori (warna) + landing station (ukuran = jumlah kabel) + opsi data center."""
    fig = peta_dasar()
    for kat in ["transit", "domestik", "internasional"]:
        if kat not in kategori_tampil:
            continue
        lebar = 1.2 if kat == "transit" else 1.8
        tambah_garis(fig, ids_kategori(kat, "aktif"), LABEL_KATEGORI[kat].split(" (")[0], WARNA_KATEGORI[kat], lebar,
                     0.55 if kat == "transit" else 0.9)
        if tampil_rencana:
            tambah_garis(fig, ids_kategori(kat, "rencana"), f"Rencana ({kat})", WARNA_RENCANA, 1.4, 0.7)
    if tampil_landing:
        df = landing[landing["n_kabel"] > 0] if not tampil_rencana else landing
        ukuran = (5 + 2.2 * df["n_kabel"].clip(upper=14)).tolist()
        tambah_landing(fig, df, WARNA_LANDING, "Landing station (ukuran = jumlah kabel)", ukuran)
    if tampil_dc:
        teks = [f"<b>{r.nama}</b><br>{r.operator} · {r.kabupaten_kota}<br>{r.kapasitas_it_mw} MW · {r.status}" for r in df_dc.itertuples()]
        tambah_landing(fig, df_dc, WARNA_DC, "Data center besar", 9, teks)
    if sorot:
        tambah_garis(fig, [sorot], f"Disorot: {nama_kabel.get(sorot, sorot)}", "#ffffff", 4.5, 1.0)
    return fig


# APA: tanggal terakhir tiap dataset + umurnya, ringkasannya tampil di sidebar.
# MENGAPA: pembaca langsung tahu seberapa baru data yang dilihat, dan pipeline pembaruan
# yang macet cepat terlihat.
KESEGARAN = [
    kesegaran.ringkas_dataset("Kabel laut & landing station", [data.meta["dibangun"]], "statis", baris=len(data.kabel)),
]
st.sidebar.caption(kesegaran.teks_lencana(KESEGARAN[0]))
tampil_tips = st.sidebar.toggle("💡 Tips per tab", value=True,
                                 help="Satu tips singkat di atas setiap tab, berganti setiap hari.")


def tampilkan_tip(label: str) -> None:
    """Satu tips singkat di atas tab, berganti setiap hari (lihat src/panduan.py)."""
    tip = panduan.tip_hari_ini(label) if tampil_tips else None
    if tip:
        st.caption(panduan.teks_tip(tip))


# ----------------------------------------------------------------------------
# 5. TAB
# ----------------------------------------------------------------------------
LABEL_TAB = ["🗺️ The map", "✂️ Cut the cable", "🌏 Gateways", "🏝️ Landing stations", "📋 Data & Sources", "🧭 How it works"]
# APA: tiga langkah pertama untuk pengunjung baru (lihat src/mulai_cepat.py). MENGAPA: aplikasi ini punya
# banyak tab; pengunjung yang baru datang langsung tahu harus mulai dari mana.
with st.expander(mulai_cepat.JUDUL, expanded=False):
    st.markdown(mulai_cepat.teks_mulai(LABEL_TAB))
tab_peta, tab_putus, tab_gateway, tab_landing, tab_data, tab_cara = st.tabs(LABEL_TAB)

# ---------------------------------------------------------------- 5a. PETA
with tab_peta:
    tampilkan_tip(LABEL_TAB[0])
    c1, c2 = st.columns([3, 1])
    c1.subheader("Jaringan kabel bawah laut Indonesia")
    pilihan_sorot = ["(tidak ada)"] + kabel_idn.sort_values("nama")["nama"].tolist()
    nama_sorot = c2.selectbox("Sorot satu kabel", pilihan_sorot, index=0, label_visibility="collapsed")
    id_sorot = None if nama_sorot == "(tidak ada)" else kabel_idn.loc[kabel_idn["nama"] == nama_sorot, "id"].iloc[0]
    temuan = jaringan.temuan_cepat(data, pd.Timestamp.now(tz="Asia/Jakarta").year)
    if temuan:
        st.markdown("**Temuan cepat:**\n" + "\n".join(f"- {k}" for k in temuan))
    aksesibel.tampilkan_grafik(st, "g1", peta_jaringan(id_sorot), width="stretch", key="peta_utama")

    if id_sorot:
        k = data.kabel.set_index("id").loc[id_sorot]
        lp = data.landing_dari_kabel(id_sorot)
        nama_lp = landing.set_index("id").loc[lp, "nama"].tolist()
        a, b, c, d = st.columns(4)
        a.metric("Status", "Aktif" if k["status"] == "aktif" else "Rencana")
        b.metric("Siap pakai (RFS)", str(k["rfs"]) if pd.notna(k["rfs"]) else "-")
        c.metric("Panjang", f"{angka(k['panjang_km'])} km" if pd.notna(k["panjang_km"]) else "-")
        d.metric("Landing station", len(lp))
        st.markdown(
            f"**Kategori:** {LABEL_KATEGORI[k['kategori']]}  \n"
            f"**Pemilik:** {k['pemilik'] or '-'}  \n**Pemasok:** {k['pemasok'] or '-'}  \n"
            f"**Mendarat di:** {', '.join(nama_lp)}  \n[Halaman kabel di Submarine Cable Map]({k['url']})"
        )

    st.info(
        "💡 **Cara membaca peta.** Garis **biru** adalah kabel internasional (mendarat di Indonesia dan di negara lain), "
        "garis **oranye** kabel domestik antar pulau, garis **abu-abu** (opsional) kabel kawasan yang hanya lewat. "
        "Titik putih adalah landing station: tempat kabel naik ke darat; semakin besar titiknya, semakin banyak kabel yang "
        "mendarat. Perhatikan betapa padatnya Batam-Singapura dan Teluk Jakarta dibanding Indonesia timur."
    )

    with st.expander("⚖️ Bandingkan dua kabel", expanded=False):
        nama_ke_id = dict(zip(kabel_idn["nama"], kabel_idn["id"]))
        daftar_nama_kabel = sorted(nama_ke_id)
        b1, b2 = st.columns(2)
        kabel_a = b1.selectbox("Kabel pertama", daftar_nama_kabel, index=0, key="banding_kabel_a")
        kabel_b = b2.selectbox("Kabel kedua", daftar_nama_kabel, index=min(1, len(daftar_nama_kabel) - 1), key="banding_kabel_b")
        banding = jaringan.bandingkan_kabel(data, nama_ke_id[kabel_a], nama_ke_id[kabel_b])
        label_b = kabel_b if kabel_b != kabel_a else f"{kabel_b} (2)"
        st.dataframe(banding.rename(columns={"metrik": "", "a": kabel_a, "b": label_b}), hide_index=True, width="stretch")
        st.caption("Landing bersama = tempat kedua kabel naik ke darat yang sama; gangguan di sana bisa memutus keduanya sekaligus.")

    tahun_ini = pd.Timestamp.now(tz="Asia/Jakarta").year
    tua = jaringan.kabel_menua(data, tahun_ini)
    with st.expander(f"⏳ Kabel yang mendekati akhir umur desain ({len(tua)})", expanded=False):
        st.caption(f"Umur desain kabel laut umumnya {jaringan.UMUR_DESAIN_TAHUN} tahun. Daftar ini berisi kabel aktif "
                   "yang sisa umurnya 5 tahun atau kurang; angka negatif berarti sudah melewati umur desain.")
        st.dataframe(
            tua.drop(columns="id").rename(columns={"nama": "Kabel", "kategori": "Kategori", "tahun_rfs": "RFS",
                                                   "umur": "Umur (tahun)", "sisa_umur": "Sisa umur (tahun)"}),
            hide_index=True, width="stretch",
        )

    with st.expander("📜 Daftar kabel yang mendarat di Indonesia", expanded=False):
        tabel = kabel_idn[["nama", "kategori", "status", "tahun_rfs", "panjang_km", "n_landing", "n_landing_indonesia", "negara", "pemilik"]].copy()
        tabel["negara"] = tabel["negara"].str.replace("|", ", ", regex=False)
        tabel = tabel.rename(columns={"nama": "Kabel", "kategori": "Kategori", "status": "Status", "tahun_rfs": "RFS",
                                      "panjang_km": "Panjang (km)", "n_landing": "Landing", "n_landing_indonesia": "…di Indonesia",
                                      "negara": "Negara", "pemilik": "Pemilik"})
        st.dataframe(tabel.sort_values(["Kategori", "Status", "Kabel"]), hide_index=True, height=420,
                     column_config={"Panjang (km)": st.column_config.NumberColumn(format="%d")})

    if mode_belajar:
        with st.expander("🎓 Dari GeoJSON ke garis di peta"):
            st.markdown(
                """
Geometri setiap kabel disimpan sebagai **MultiLineString** GeoJSON: daftar garis, setiap garis daftar titik `[lon, lat]`.
Plotly bisa menggambar banyak garis dalam satu *trace* kalau deret koordinatnya dipisah `None`:

```python
lon, lat, teks = [], [], []
for garis in fitur["geometry"]["coordinates"]:
    for x, y in garis:
        lon.append(x); lat.append(y); teks.append(nama_kabel)
    lon.append(None); lat.append(None); teks.append(None)   # "angkat pena"
fig.add_trace(go.Scattermap(lon=lon, lat=lat, mode="lines", hovertext=teks))
```

Satu trace per kategori (bukan satu per kabel) membuat peta ringan dan legendanya tetap rapi. Kode: fungsi
`garis_kabel` dan `tambah_garis` di `app.py`. Data dibangun oleh `scripts/bangun_data.py` dari API publik
Submarine Cable Map, lalu disaring: kabel yang mendarat di Indonesia, plus kabel yang hanya melintas kotak
perairan Indonesia (`src/wilayah.py: KOTAK_INDONESIA`).
"""
            )

# ---------------------------------------------------------------- 5b. SIMULASI
with tab_putus:
    tampilkan_tip(LABEL_TAB[1])
    st.subheader("Kalau kabel ini putus, siapa yang gelap?")
    st.caption(
        "Pilih cara memutus, lalu lihat landing station mana yang kehilangan jalur. Model: kabel yang diputus dianggap mati "
        "seluruhnya; dua landing station senegara dalam radius darat dianggap tersambung lewat darat (atur di sidebar)."
    )
    cara = st.radio(
        "Cara memutus",
        ["Pilih kabel sendiri", "Satu landing station mati", "Semua kabel ke satu negara", "Gangguan di satu area laut"],
        horizontal=True,
    )
    kabel_pilihan = kabel_idn if sertakan_rencana else kabel_aktif
    putus: set[str] = set()
    kotak_aktif: Kotak | None = None

    if cara == "Pilih kabel sendiri":
        # APA: default = kabel internasional terbesar yang mendarat di Jakarta, supaya ada contoh saat halaman dibuka.
        default = [n for n in ["Indonesia Global Gateway (IGG) System", "SeaMeWe-5"] if n in kabel_pilihan["nama"].values]
        nama_terpilih = st.multiselect("Kabel yang diputus", kabel_pilihan.sort_values("nama")["nama"].tolist(), default=default)
        putus = set(kabel_pilihan.loc[kabel_pilihan["nama"].isin(nama_terpilih), "id"])
    elif cara == "Satu landing station mati":
        urut = landing_idn_aktif.sort_values(["n_kabel", "nama"], ascending=[False, True])
        label = {r.id: f"{r.kota} ({r.n_kabel} kabel)" for r in urut.itertuples()}
        id_lp = st.selectbox("Landing station", list(label), format_func=label.get)
        putus = skenario.kabel_di_landing(data, id_lp, hanya_aktif=not sertakan_rencana)
        st.caption("Semua kabel yang mendarat di stasiun ini dianggap mati: kebakaran, banjir, pemadaman listrik panjang, atau sabotase di satu titik.")
    elif cara == "Semua kabel ke satu negara":
        negara = st.selectbox("Negara tujuan", gateway["negara"].tolist())
        putus = skenario.kabel_ke_negara(data, negara, hanya_aktif=not sertakan_rencana)
        st.caption("Skenario geopolitik: seluruh kabel internasional yang mendarat di negara itu tidak bisa dipakai.")
    else:
        pilih = st.selectbox("Area laut", [k.nama for k in AREA_PRESET])
        kotak_aktif = next(k for k in AREA_PRESET if k.nama == pilih)
        st.caption(f"📍 {kotak_aktif.keterangan} Semua kabel yang garisnya melewati kotak ini dianggap putus "
                   "(gempa, longsor bawah laut, jangkar kapal, atau sabotase).")
        putus = skenario.kabel_lewat_kotak(data, kotak_aktif, hanya_aktif=not sertakan_rencana)

    if not putus:
        st.warning("Belum ada kabel yang dipilih. Pilih minimal satu kabel untuk menjalankan simulasi.")
    else:
        hasil = jaringan.simulasi(data, putus, sertakan_rencana=sertakan_rencana, radius_darat_km=radius_darat)
        ringkas = jaringan.ringkas_angka(hasil)
        hasil_aktif = hasil[hasil["n_kabel_awal"] > 0]

        st.markdown("**Kabel yang diputus:** " + " · ".join(f"`{nama_kabel.get(i, i)}`" for i in sorted(putus, key=lambda i: nama_kabel.get(i, i))))
        m1, m2, m3, m4, m5, m6 = st.columns(6)
        m1.metric("Kabel putus", len(putus))
        m2.metric("Gelap total", ringkas["gelap"], help=PENJELASAN_STATUS["Gelap total"])
        m3.metric("Terputus dari dunia", ringkas["terputus"], help=PENJELASAN_STATUS["Terputus dari dunia"])
        m4.metric("Hidup lewat darat", ringkas["darat"], help=PENJELASAN_STATUS["Hidup lewat darat"])
        m5.metric("Rentan", ringkas["rentan"], help=PENJELASAN_STATUS["Rentan (1 kabel tersisa)"])
        m6.metric("Pintu keluar", f"{ringkas['pintu_sisa']} / {ringkas['pintu_awal']}",
                  delta=ringkas["pintu_sisa"] - ringkas["pintu_awal"],
                  help="Jumlah kabel internasional berbeda yang masih bisa dijangkau dari landing station paling terhubung")

        # Peta dampak: kabel putus merah, kabel lain redup, landing station berwarna status
        fig = peta_dasar(tinggi=620)
        sisa_ids = [i for i in (kabel_pilihan["id"]) if i not in putus]
        tambah_garis(fig, sisa_ids, "Kabel lain", "#3b4a63", 1.2, 0.8)
        tambah_garis(fig, sorted(putus), "Kabel putus", WARNA_PUTUS, 3.0, 1.0)
        if kotak_aktif:
            tambah_kotak(fig, kotak_aktif)
        for status in reversed(STATUS):
            sub = hasil_aktif[hasil_aktif["status"] == status]
            if len(sub) == 0:
                continue
            teks = [
                f"<b>{r.nama}</b><br>{r.status}<br>Kabel: {r.n_kabel_awal} → {r.n_kabel_sisa}"
                f"<br>Pintu internasional terjangkau: {r.pintu_awal} → {r.pintu_sisa}"
                + (f"<br><span style='font-size:11px'>Hilang: {r.kabel_hilang}</span>" if r.kabel_hilang else "")
                for r in sub.itertuples()
            ]
            ukuran = 7 if status == "Aman" else 12
            tambah_landing(fig, sub, WARNA_STATUS[status], status, ukuran, teks)
        aksesibel.tampilkan_grafik(st, "g2", fig, width="stretch", key="peta_dampak")

        kiri, kanan = st.columns([1, 1])
        tabel_wil = jaringan.ringkas_wilayah(hasil)
        panjang = tabel_wil[STATUS].reset_index().melt(id_vars="wilayah", var_name="status", value_name="jumlah")
        panjang = panjang[panjang["jumlah"] > 0]
        fig_w = px.bar(
            panjang, x="jumlah", y="wilayah", color="status", orientation="h", color_discrete_map=WARNA_STATUS,
            category_orders={"status": STATUS, "wilayah": tabel_wil.index.tolist()},
            title="Landing station per wilayah, menurut status", labels={"jumlah": "Landing station", "wilayah": ""},
        )
        fig_w = rapikan(fig_w, 420)
        fig_w.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.12, x=0), margin=dict(t=50, b=10))
        aksesibel.tampilkan_grafik(kiri, "g3", fig_w, width="stretch", key="bar_wilayah")

        terdampak = hasil_aktif[hasil_aktif["status"] != "Aman"][
            ["kota", "wilayah", "status", "n_kabel_awal", "n_kabel_sisa", "pintu_awal", "pintu_sisa", "kabel_hilang"]
        ].rename(columns={"kota": "Landing station", "wilayah": "Wilayah", "status": "Status", "n_kabel_awal": "Kabel awal",
                          "n_kabel_sisa": "Kabel sisa", "pintu_awal": "Pintu awal", "pintu_sisa": "Pintu sisa", "kabel_hilang": "Kabel hilang"})
        kanan.markdown(f"**{len(terdampak)} landing station terdampak** dari {ringkas['n_landing']}")
        kanan.dataframe(terdampak, hide_index=True, height=360)

        with st.expander("ℹ️ Arti setiap status"):
            for s in STATUS:
                st.markdown(f"<span style='color:{WARNA_STATUS[s]}'>●</span> **{s}**: {PENJELASAN_STATUS[s]}", unsafe_allow_html=True)
            st.markdown(
                "**Pintu keluar internasional** = jumlah kabel internasional berbeda yang bisa dicapai dari suatu landing station "
                "lewat rantai kabel/darat apa pun. Angka di kartu adalah nilai tertinggi di antara semua landing station."
            )

        if mode_belajar:
            with st.expander("🎓 Jaringan kabel sebagai graf"):
                st.markdown(
                    """
Simulasinya adalah soal **graf**: simpul = landing station, sisi = kabel. Satu kabel dengan *n* landing station
menjadi sisi di antara semua pasangannya (kabel punya cabang, dan data publik tidak menyimpan urutan segmen).
Memutus kabel = menghapus semua sisi berlabel kabel itu, lalu bertanya: komponen terhubung mana yang masih
memuat simpul luar negeri?

```python
G = nx.Graph()
for id_kabel, simpul in landing_per_kabel.items():      # kabel aktif yang tidak diputus
    for a, b in combinations(simpul, 2):
        G.add_edge(a, b)
for komp in nx.connected_components(G):
    ada_asing = any(negara[n] != "Indonesia" for n in komp)
```

Sisi "darat" ditambahkan untuk pasangan landing station senegara yang berjarak kurang dari radius (haversine),
karena Jakarta, Ancol, dan Tanjung Pakis jelas tersambung lewat serat optik darat meski datanya tidak mencatat itu.
Coba geser radius ke 0 di sidebar dan ulangi skenario "Semua kabel ke Singapura": tanpa sisi darat, hampir seluruh
Indonesia timur terlihat terputus; dengan sisi darat 60 km, hasilnya jauh lebih masuk akal. Itulah bedanya model dan
kenyataan, dan mengapa setiap asumsi harus ditulis.

Kode: `src/jaringan.py` (`bangun_graf`, `simulasi`, `tentukan_status`), diuji di `tests/test_jaringan.py` dengan
jaringan mainan sembilan simpul.
"""
                )
            with st.expander("🎓 Memilih kabel lewat kotak di laut"):
                st.markdown(
                    """
Untuk skenario area, setiap ruas garis kabel diuji terhadap persegi dengan algoritma **Liang-Barsky**: parameter
*t* di sepanjang ruas dipotong oleh empat sisi kotak; kalau selang *t* yang tersisa tidak kosong, ruas itu melintasi
kotak. Mengecek titik sudut saja tidak cukup, karena ruas kabel di laut lepas bisa ratusan kilometer panjangnya.

```python
for p, q in ((-dx, x1 - lon_min), (dx, lon_max - x1), (-dy, y1 - lat_min), (dy, lat_max - y1)):
    t = q / p
    t0, t1 = (max(t0, t), t1) if p < 0 else (t0, min(t1, t))
return t0 <= t1
```
Kode: `src/skenario.py` (`segmen_memotong_kotak`, `kabel_lewat_kotak`), diuji di `tests/test_skenario.py`.
"""
                )

# ---------------------------------------------------------------- 5c. GATEWAY
    st.markdown("#### Kabel mana yang paling kritis?")
    if st.toggle("Hitung dampak tiap kabel kalau putus sendirian", value=False,
                 help="Menjalankan simulasi untuk setiap kabel aktif (sekitar 60 kali). Hasilnya disimpan di cache."):
        kritis = peringkat_kritis(sertakan_rencana, radius_darat)
        st.dataframe(
            kritis.drop(columns="id").rename(columns={
                "nama": "Kabel", "kategori": "Kategori", "terputus": "Landing terputus",
                "gelap_total": "…gelap total", "rentan": "Jadi rentan (1 kabel)",
            }),
            hide_index=True, width="stretch",
        )
        st.caption("Kabel di urutan atas adalah single point of failure: kabel tunggal yang kalau putus "
                   "langsung memutus satu atau beberapa landing station dari dunia.")

with tab_gateway:
    tampilkan_tip(LABEL_TAB[2])
    st.subheader("Ke mana kabel internasional Indonesia pergi?")
    st.caption("Satu kabel bisa mendarat di beberapa negara sekaligus, sehingga total persen melebihi 100%.")
    gateway_df = jaringan.gateway_luar_negeri(data, sertakan_rencana=sertakan_rencana)
    c1, c2 = st.columns([1, 1])
    fig = px.bar(
        gateway_df.head(12), x="n_kabel", y="negara", orientation="h", text="persen",
        title=f"Jumlah kabel internasional per negara tujuan ({'aktif + rencana' if sertakan_rencana else 'aktif'})",
        labels={"n_kabel": "Kabel", "negara": ""}, hover_data={"kabel": True, "persen": False},
        color="n_kabel", color_continuous_scale=["#1e3a5f", "#22d3ee"],
    )
    fig.update_traces(texttemplate="%{text}%", textposition="outside", cliponaxis=False)
    fig.update_layout(coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
    aksesibel.tampilkan_grafik(c1, "g4", rapikan(fig, 460), width="stretch", key="bar_gateway")

    # Sankey: landing station Indonesia -> negara tujuan
    kabel_int = kabel_idn[(kabel_idn["kategori"] == "internasional") & (kabel_idn["status"].isin(["aktif", "rencana"] if sertakan_rencana else ["aktif"]))]
    rel = data.relasi[data.relasi["id_kabel"].isin(kabel_int["id"])].merge(
        data.landing[["id", "kota", "negara"]], left_on="id_landing", right_on="id")
    sisi_idn = rel[rel["negara"] == "Indonesia"][["id_kabel", "kota"]]
    sisi_asing = rel[rel["negara"] != "Indonesia"][["id_kabel", "negara"]].drop_duplicates()
    alur = sisi_idn.merge(sisi_asing, on="id_kabel").groupby(["kota", "negara"]).size().reset_index(name="n")
    simpul = alur["kota"].unique().tolist() + alur["negara"].unique().tolist()
    idx = {n: i for i, n in enumerate(simpul)}
    fig_s = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(label=simpul, pad=12, thickness=14, color=["#f59e0b"] * alur["kota"].nunique() + ["#22d3ee"] * alur["negara"].nunique(),
                  line=dict(width=0)),
        link=dict(source=alur["kota"].map(idx), target=alur["negara"].map(idx), value=alur["n"],
                  color="rgba(34,211,238,0.25)",
                  hovertemplate="%{source.label} → %{target.label}: %{value} kabel<extra></extra>"),
    ))
    fig_s.update_layout(title="Landing station Indonesia → negara tujuan (lebar = jumlah kabel)")
    aksesibel.tampilkan_grafik(c2, "g5", rapikan(fig_s, 460), width="stretch", key="sankey")

    st.info(
        f"💡 **Singapura adalah pintu utama.** {persen_sg}% kabel internasional aktif Indonesia mendarat di Singapura, "
        "karena di sanalah pusat pertukaran data Asia Tenggara dan ujung kabel lintas benua. Jalur lain yang tidak lewat "
        "Singapura: ke Malaysia dari Sumatra dan Batam, serta ke Guam/Amerika lewat Manado (SEA-US) dan Jakarta (Bifrost, Echo, Apricot) "
        "yang juga mampir di Singapura. Coba skenario \"Semua kabel ke satu negara → Singapore\" di tab sebelumnya."
    )

    st.subheader("Siapa pemilik kabelnya?")
    pemilik = jaringan.pemilik_teratas(data, sertakan_rencana, teratas=15)
    if pemilik.empty:
        st.info("Data pemilik kabel tidak tersedia.")
    else:
        fig_p = px.bar(
            pemilik.iloc[::-1], x=["domestik", "internasional"], y="pemilik", orientation="h",
            title="Jumlah kabel per pemilik (anggota konsorsium dihitung masing-masing)",
            labels={"value": "Kabel", "pemilik": "", "variable": ""},
            color_discrete_map={k: WARNA_KATEGORI[k] for k in ("domestik", "internasional")},
            hover_data={"panjang_km": ":,.0f"},
        )
        aksesibel.tampilkan_grafik(st, "g6", rapikan(fig_p, 460), width="stretch", key="bar_pemilik")

    st.subheader("Kapan kabel-kabel ini dibangun?")
    per_tahun = jaringan.kabel_per_tahun(data)
    per_tahun["kelompok"] = per_tahun.apply(lambda r: f"{r['kategori']} ({r['status']})", axis=1)
    warna_kelompok = {"internasional (aktif)": WARNA_KATEGORI["internasional"], "domestik (aktif)": WARNA_KATEGORI["domestik"],
                      "internasional (rencana)": WARNA_RENCANA, "domestik (rencana)": "#c4b5fd"}
    fig_t = px.bar(per_tahun, x="tahun_rfs", y="jumlah", color="kelompok", color_discrete_map=warna_kelompok,
                   title="Jumlah kabel menurut tahun siap pakai (RFS)", labels={"tahun_rfs": "Tahun", "jumlah": "Kabel", "kelompok": ""})
    fig_t.update_layout(bargap=0.15)
    aksesibel.tampilkan_grafik(st, "g7", rapikan(fig_t, 360), width="stretch", key="bar_tahun")
    st.caption("Gelombang 2018-2019 adalah Palapa Ring (barat, tengah, timur) yang menyambungkan Indonesia timur; "
               "2025-2029 diisi kabel trans-Pasifik baru (Bifrost, Echo, Apricot, Hawaiki Nui, APX West) yang mendarat di Jakarta, Batam, dan Manado.")

    if mode_belajar:
        with st.expander("🎓 Membaca sankey dan menghitung dependensi"):
            st.markdown(
                """
Persentase per negara dihitung dari tabel relasi yang berbentuk panjang:

```python
rel = relasi[relasi.id_kabel.isin(kabel_internasional)]
rel["negara"] = rel.id_landing.map(negara_landing)
asing = rel[rel.negara != "Indonesia"].drop_duplicates(["id_kabel", "negara"])
per_negara = asing.groupby("negara").id_kabel.nunique()
persen = 100 * per_negara / len(kabel_internasional)
```

`drop_duplicates` penting: SeaMeWe-5 mendarat di dua kota Malaysia tetapi tetap dihitung satu kabel untuk Malaysia.
Sankey dibuat dari pasangan (kota Indonesia, negara tujuan) per kabel; lebar pita = jumlah kabel.
Kode: `jaringan.gateway_luar_negeri` dan bagian 5c di `app.py`.
"""
            )

# ---------------------------------------------------------------- 5d. LANDING STATION
with tab_landing:
    tampilkan_tip(LABEL_TAB[3])
    st.subheader("Siapa yang punya cadangan, siapa yang tidak?")
    per_wil = (
        landing_idn_aktif.groupby("wilayah")
        .agg(landing=("id", "count"), kabel_rata=("n_kabel", "mean"),
             satu_kabel=("n_kabel", lambda s: int((s == 1).sum())),
             internasional=("n_internasional", lambda s: int((s > 0).sum())))
        .reset_index()
    )
    per_wil["persen_satu_kabel"] = (100 * per_wil["satu_kabel"] / per_wil["landing"]).round(0).astype(int)
    per_wil = per_wil.sort_values("persen_satu_kabel", ascending=False)
    c1, c2 = st.columns([1, 1])
    fig = px.bar(
        per_wil, x="landing", y="wilayah", orientation="h", text="persen_satu_kabel",
        title="Landing station per wilayah (angka = % yang hanya punya 1 kabel)",
        labels={"landing": "Landing station", "wilayah": ""}, color="persen_satu_kabel",
        color_continuous_scale=["#3fd0a4", "#ffd23f", "#ff2d55"], range_color=(0, 100),
        hover_data={"satu_kabel": True, "internasional": True, "kabel_rata": ":.1f"},
    )
    fig.update_traces(texttemplate="%{text}%", textposition="outside", cliponaxis=False)
    fig.update_layout(coloraxis_showscale=False, yaxis=dict(autorange="reversed"))
    aksesibel.tampilkan_grafik(c1, "g8", rapikan(fig, 400), width="stretch", key="bar_landing_wilayah")

    fig_h = px.histogram(landing_idn_aktif, x="n_kabel", nbins=14, title="Sebaran jumlah kabel per landing station",
                         labels={"n_kabel": "Jumlah kabel aktif"}, color_discrete_sequence=[WARNA_KATEGORI["internasional"]])
    fig_h.update_layout(yaxis_title="Landing station", bargap=0.1)
    aksesibel.tampilkan_grafik(c2, "g9", rapikan(fig_h, 400), width="stretch", key="hist_landing")

    teratas = landing_idn_aktif.sort_values("n_kabel", ascending=False).head(3)
    st.info(
        "💡 **Yang terbaca dari data.** "
        + "; ".join(f"**{r.kota}** {r.n_kabel} kabel" for r in teratas.itertuples())
        + f". Sementara itu **{int((landing_idn_aktif['n_kabel'] == 1).sum())} dari {len(landing_idn_aktif)}** landing station "
        "hanya disinggahi satu kabel; kebanyakan di Indonesia timur dan pulau-pulau kecil, tempat satu kabel adalah satu-satunya "
        "jalan keluar (selain satelit dan radio). Di model ini stasiun semacam itu langsung \"gelap total\" bila kabelnya putus, "
        "kecuali ada landing station lain dalam radius darat."
    )

    teks_landing = st.text_input("🔎 Cari landing station", placeholder="mis. papua, batam, palapa ring")
    landing_cari = wilayah.cari_landing(landing_idn, teks_landing)
    if teks_landing.strip():
        st.caption(f"{len(landing_cari)} dari {len(landing_idn)} landing station cocok.")
    tabel = landing_cari.sort_values(["n_kabel", "nama"], ascending=[False, True])[
        ["kota", "wilayah", "n_kabel", "n_internasional", "daftar_kabel", "lat", "lon"]
    ].rename(columns={"kota": "Landing station", "wilayah": "Wilayah", "n_kabel": "Kabel aktif", "n_internasional": "…internasional",
                      "daftar_kabel": "Kabel", "lat": "Lat", "lon": "Lon"})
    st.dataframe(tabel, hide_index=True, height=420,
                 column_config={"Lat": st.column_config.NumberColumn(format="%.2f"), "Lon": st.column_config.NumberColumn(format="%.2f")})

    if mode_belajar:
        with st.expander("🎓 Dari koordinat ke wilayah"):
            st.markdown(
                """
Submarine Cable Map hanya memberi nama kota dan koordinat, tanpa provinsi. Supaya hasil bisa dikelompokkan, setiap
titik dipetakan ke tujuh wilayah besar dengan aturan kotak lintang-bujur yang diperiksa berurutan (Papua dulu, lalu
Maluku, dan seterusnya) karena kotaknya saling tumpang tindih di tepinya:

```python
if lon >= 135.0 or (lon >= 130.3 and lat >= -4.7):   return "Papua"
if (lon >= 125.5 and -9.0 < lat < 2.5) or (lon >= 124.3 and -3.5 < lat < 0.0): return "Maluku"
if lat < -7.8 and lon >= 114.45:                      return "Bali & Nusa Tenggara"
...
```
Aturan sekasar ini cukup untuk 146 titik yang ada dan diuji dengan 38 kota di `tests/test_wilayah.py`. Kalau suatu
hari ada titik yang salah wilayah, tambahkan kota itu ke daftar uji dulu, baru perbaiki aturannya: itu cara kerja
*test-driven* yang paling sederhana.
"""
            )

# ---------------------------------------------------------------- 5e. DATA & SOURCES
with tab_data:
    tampilkan_tip(LABEL_TAB[4])
    st.subheader("Sumber data dan keterbatasan")
    st.markdown(
        f"""
| Data | Sumber | Keterangan |
|---|---|---|
| Daftar kabel, landing station, pemilik, panjang, tahun RFS, geometri | [Submarine Cable Map](https://www.submarinecablemap.com) oleh TeleGeography, API publik `api/v3` | Snapshot **{data.meta.get('dibangun', '-')}**: {data.meta.get('n_kabel_dunia')} kabel di dunia → {len(kabel_idn)} mendarat di Indonesia ({int((kabel_idn['status']=='aktif').sum())} aktif, {int((kabel_idn['status']=='rencana').sum())} rencana) + {int((data.kabel['kategori']=='transit').sum())} kabel kawasan. Lisensi CC BY-NC-SA 3.0, dipakai di sini untuk tujuan edukasi non-komersial dengan atribusi |
| Pembagian wilayah | `src/wilayah.py` | Aturan kotak lintang-bujur buatan sendiri, bukan batas administratif |
| Area laut untuk skenario | `src/skenario.py` | Delapan kotak kasar (Selat Sunda, Batam-Singapura, Selat Malaka, Teluk Jakarta, Selat Lombok, Selat Makassar, Laut Sulawesi, Laut Banda) |
| Lokasi data center | Proyek [dc-impact-dashboard](https://github.com/Avalon2222/dc-impact-dashboard) | 27 data center besar, hanya lapisan peta opsional |

**Yang tidak ada di data dan tidak dimodelkan**

- **Kapasitas** (Tbps) dan lalu lintas sebenarnya. Dua kabel tua dan satu kabel baru dihitung sama-sama "satu kabel", padahal kapasitasnya bisa beda puluhan kali.
- **Topologi segmen.** Kabel dengan cabang (misalnya SeaMeWe-5 atau Palapa Ring) diperlakukan sebagai satu kesatuan: putus di mana pun, seluruh kabel dianggap mati.
- **Jaringan darat** di dalam pulau dan lintas batas (Kalimantan-Sarawak, Papua-PNG), kecuali pendekatan radius darat di sidebar.
- **Satelit dan radio** sebagai cadangan, serta kebijakan *rerouting* operator.
- **Lokasi persis** landing station dan jalur kabel: operator sering memublikasikan titik yang disederhanakan untuk alasan keamanan.
- Nama kota kadang ganda di sumber (misalnya *Benculuk* dan *Beculuk*, *Sangata* dan *Sangatta*) karena berasal dari pengumuman operator yang berbeda. Radius darat otomatis menyatukan pasangan semacam ini.

Rincian lengkap setiap sumber ada di `data/SUMBER_DATA.md`.
"""
    )
    st.download_button("📝 Unduh laporan Markdown", laporan.laporan_markdown(data, pd.Timestamp.now(tz="Asia/Jakarta").year).encode("utf-8"),
                       "laporan_kabel_laut.md", "text/markdown",
                       help="Angka utama jaringan, gerbang luar negeri, kabel paling kritis, dan pemilik teratas dalam format Markdown.")
    with st.expander("📣 Teks ringkas untuk dibagikan"):
        st.caption("Satu paragraf (maks. 280 karakter) yang merangkum jaringan kabel Indonesia. Salin dari kotak di bawah.")
        st.code(laporan.teks_bagikan(data, pd.Timestamp.now(tz="Asia/Jakarta").year), language=None)
    with st.expander("🩺 Cek kualitas data"):
        st.caption("Pemeriksaan otomatis: ID ganda, kategori atau status tidak dikenal, tahun RFS tidak wajar, koordinat landing, "
                   "relasi yang menggantung, kabel dengan kurang dari dua landing. Baris berstatus *perhatian* perlu dicek.")
        st.dataframe(laporan.cek_kualitas(data), width="stretch", hide_index=True)
    st.markdown("**Download data (CSV/JSON)**")
    d1, d2, d3, d4 = st.columns(4)
    d1.download_button("kabel.csv", data.kabel.to_csv(index=False).encode("utf-8"), "kabel.csv", "text/csv", width="stretch")
    d2.download_button("landing_station.csv", data.landing.to_csv(index=False).encode("utf-8"), "landing_station.csv", "text/csv", width="stretch")
    d3.download_button("kabel_landing.csv", data.relasi.to_csv(index=False).encode("utf-8"), "kabel_landing.csv", "text/csv", width="stretch")
    with open(muat_data.DATA / "kabel_geo.json", "rb") as fh:
        d4.download_button("kabel_geo.json", fh.read(), "kabel_geo.json", "application/geo+json", width="stretch")

# ---------------------------------------------------------------- 5f. HOW IT WORKS
with tab_cara:
    tampilkan_tip(LABEL_TAB[5])
    # APA: cakupan dan umur setiap dataset. MENGAPA: rincian dari lencana 🕒 di sidebar.
    with st.expander("📅 Cakupan & kesegaran data"):
        st.caption("Tanggal terakhir tiap dataset dibanding hari ini. Status mengikuti jadwal pembaruan sumbernya: "
                   "🟢 sesuai jadwal, 🟡 mulai terlambat, 🔴 jauh lewat jadwal, ⚪ arsip yang memang tidak diperbarui.")
        st.dataframe(kesegaran.tabel_kesegaran(KESEGARAN), hide_index=True, width="stretch")
    # APA: kamus data per berkas dan kolom. MENGAPA: jenis, isi kosong, dan rentang tiap kolom kelihatan tanpa membuka
    # berkasnya; dokumen Markdown-nya bisa diunduh.
    with st.expander(kamus_data.JUDUL):
        st.caption(kamus_data.PENGANTAR)
        kamus = muat_kamus_data()
        if not kamus:
            st.info(kamus_data.TANPA_DATA)
        else:
            st.caption(kamus_data.teks_ringkasan(kamus))
            st.dataframe(pd.DataFrame(kamus_data.tabel_berkas(kamus)), hide_index=True, width="stretch")
            pilihan_kamus = st.selectbox("Berkas", [b.nama for b in kamus], key="kamus_berkas")
            berkas_kamus = next(b for b in kamus if b.nama == pilihan_kamus)
            st.dataframe(pd.DataFrame(kamus_data.tabel_kolom(berkas_kamus)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh kamus data (.md)", kamus_data.teks_markdown(kamus),
                               kamus_data.NAMA_BERKAS, "text/markdown", key="unduh_kamus")
    # APA: korelasi dua kolom angka. MENGAPA: "apakah X naik kalau Y naik?" sering dijawab dengan perasaan; dua ukuran yang
    # berdampingan plus diagram pencarnya menunjukkan kapan jawabannya kuat dan kapan hanya ditarik satu nilai ekstrem.
    with st.expander(korelasi.JUDUL):
        st.caption(korelasi.PENGANTAR)
        kr_tabel = muat_tabel_korelasi()
        if not kr_tabel:
            st.info(korelasi.TANPA_DATA)
        else:
            kr_nama = list(kr_tabel)
            kr_berkas = st.selectbox(
                "Berkas data", kr_nama, key="korelasi_berkas",
                index=kr_nama.index(korelasi.BERKAS_CONTOH) if korelasi.BERKAS_CONTOH in kr_nama else 0,
            )
            kr_df = kr_tabel[kr_berkas]
            kr_pasangan = korelasi.semua_pasangan(kr_df, korelasi.kolom_angka(kr_df))
            kr_opsi = [k.label for k in kr_pasangan]
            kr_contoh = " × ".join(korelasi.CONTOH)
            kr_pilihan = st.selectbox("Pasangan kolom (paling erat di atas)", kr_opsi, key="korelasi_pasangan",
                                      index=kr_opsi.index(kr_contoh) if kr_contoh in kr_opsi else 0)
            kr_hasil = kr_pasangan[kr_opsi.index(kr_pilihan)]
            st.caption(korelasi.teks_ringkasan(kr_hasil))
            aksesibel.tampilkan_grafik(st, "korelasi", korelasi.grafik(kr_df, kr_hasil, template=TEMPLATE),
                                       deskripsi=korelasi.deskripsi(kr_df, kr_hasil), width="stretch",
                                       key="grafik_korelasi")
            st.dataframe(pd.DataFrame(korelasi.tabel_pasangan(kr_pasangan)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua pasangan (.csv)", korelasi.csv_pasangan(kr_pasangan),
                               "korelasi_pasangan.csv", "text/csv", key="unduh_korelasi")
    # APA: sebaran satu kolom angka dan baris yang menyimpang. MENGAPA: satu nilai ekstrem cukup untuk menggeser rata-rata
    # dan skala grafik; median, kuartil, dan daftar pencilan menunjukkan baris mana yang perlu dicek lebih dulu.
    with st.expander(sebaran.JUDUL):
        st.caption(sebaran.PENGANTAR)
        sb_tabel = muat_tabel_sebaran()
        if not sb_tabel:
            st.info(sebaran.TANPA_DATA)
        else:
            sb_nama = list(sb_tabel)
            sb_berkas = st.selectbox(
                "Berkas data", sb_nama, key="sebaran_berkas",
                index=sb_nama.index(sebaran.BERKAS_CONTOH) if sebaran.BERKAS_CONTOH in sb_nama else 0,
            )
            sb_df = sb_tabel[sb_berkas]
            sb_opsi = sebaran.kolom_angka(sb_df)
            sb_awal = sebaran.kolom_bawaan(sb_df)
            sb_kiri, sb_kanan = st.columns(2)
            sb_kolom = sb_kiri.selectbox("Kolom angka", sb_opsi, key="sebaran_kolom",
                                         index=sb_opsi.index(sb_awal) if sb_awal in sb_opsi else 0)
            sb_pengali = sb_kanan.radio("Batas pencilan", sebaran.PILIHAN_PENGALI, horizontal=True,
                                        key="sebaran_pengali", format_func=sebaran.format_pengali)
            sb_hasil = sebaran.ringkas(sb_df, sb_kolom, sb_pengali)
            st.caption(sebaran.teks_ringkasan(sb_hasil))
            aksesibel.tampilkan_grafik(st, "sebaran", sebaran.grafik(sb_df, sb_hasil, template=TEMPLATE),
                                       width="stretch", key="grafik_sebaran")
            st.dataframe(pd.DataFrame(sebaran.tabel_statistik(sb_hasil)), hide_index=True, width="stretch")
            sb_luar = sebaran.pencilan(sb_df, sb_hasil)
            if sb_luar.empty:
                st.info(sebaran.TANPA_PENCILAN)
            else:
                st.dataframe(sb_luar, hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh baris pencilan (.csv)", sebaran.csv_pencilan(sb_df, sb_hasil),
                                   sebaran.nama_berkas_csv(sb_berkas, sb_hasil), "text/csv", key="unduh_pencilan")
    # APA: tabel silang dua kolom kategori. MENGAPA: "berapa per X per Y?" butuh dua sumbu sekaligus, dan di spreadsheet
    # ini berarti pivot table manual yang mudah salah; di sini jumlah di tepi selalu utuh walau kategorinya dilipat.
    with st.expander(tabel_silang.JUDUL):
        st.caption(tabel_silang.PENGANTAR)
        ts_tabel = muat_tabel_silang()
        if not ts_tabel:
            st.info(tabel_silang.TANPA_DATA)
        else:
            ts_nama = list(ts_tabel)
            ts_berkas = st.selectbox(
                "Berkas data", ts_nama, key="silang_berkas",
                index=ts_nama.index(tabel_silang.BERKAS_CONTOH) if tabel_silang.BERKAS_CONTOH in ts_nama else 0,
            )
            ts_df = ts_tabel[ts_berkas]
            ts_baris_awal, ts_kolom_awal, ts_ukuran_awal, ts_angka_awal = tabel_silang.bawaan(ts_df)
            ts_sumbu = tabel_silang.kolom_silang(ts_df)
            ts_kiri, ts_kanan = st.columns(2)
            ts_baris = ts_kiri.selectbox("Baris", ts_sumbu, key="silang_baris", index=ts_sumbu.index(ts_baris_awal))
            ts_opsi_kolom = [s for s in ts_sumbu if s != ts_baris]
            ts_kolom = ts_kanan.selectbox("Kolom", ts_opsi_kolom, key="silang_kolom",
                                          index=ts_opsi_kolom.index(ts_kolom_awal) if ts_kolom_awal in ts_opsi_kolom else 0)
            ts_opsi_ukuran = tabel_silang.ukuran_tersedia(ts_df)
            ts_ukuran = ts_kiri.selectbox("Isi sel", ts_opsi_ukuran, key="silang_ukuran",
                                          index=ts_opsi_ukuran.index(ts_ukuran_awal))
            ts_angka = None
            if ts_ukuran != tabel_silang.BARIS:
                ts_opsi_angka = tabel_silang.kolom_angka(ts_df)
                ts_angka = ts_kanan.selectbox("Kolom angka", ts_opsi_angka, key="silang_angka",
                                              index=ts_opsi_angka.index(ts_angka_awal) if ts_angka_awal in ts_opsi_angka else 0)
            ts_maks = st.radio("Kategori per sumbu", tabel_silang.PILIHAN_MAKS, horizontal=True, key="silang_maks",
                               index=tabel_silang.PILIHAN_MAKS.index(tabel_silang.MAKS_KATEGORI))
            ts_hasil = tabel_silang.hitung(ts_df, ts_baris, ts_kolom, ts_ukuran, ts_angka, ts_maks)
            st.caption(tabel_silang.teks_ringkasan(ts_hasil))
            ts_mode = st.radio("Tampilan", tabel_silang.tampilan_tersedia(ts_hasil), horizontal=True, key="silang_tampilan")
            st.dataframe(tabel_silang.tabel_teks(ts_hasil, ts_mode), hide_index=True, width="stretch")
            if ts_hasil.jumlah_data:
                aksesibel.tampilkan_grafik(st, "silang", tabel_silang.grafik(ts_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_silang")
            st.download_button("⬇️ Unduh tabel silang (.csv)", tabel_silang.csv_silang(ts_hasil, ts_mode),
                               tabel_silang.nama_berkas_csv(ts_berkas, ts_hasil, ts_mode), "text/csv", key="unduh_silang")
    # APA: saring baris satu berkas data dengan syarat per kolom. MENGAPA: "tunjukkan hanya baris yang ..." adalah langkah
    # pertama sebelum menghitung apa pun, dan hasilnya harus bisa dibawa pulang sebagai CSV, bukan hanya dilihat di layar.
    with st.expander(penyaring.JUDUL):
        st.caption(penyaring.PENGANTAR)
        ps_tabel = muat_tabel_penyaring()
        if not ps_tabel:
            st.info(penyaring.TANPA_DATA)
        else:
            ps_nama = list(ps_tabel)
            ps_berkas = st.selectbox(
                "Berkas data", ps_nama, key="saring_berkas",
                index=ps_nama.index(penyaring.BERKAS_CONTOH) if penyaring.BERKAS_CONTOH in ps_nama else 0,
            )
            ps_df = ps_tabel[ps_berkas]
            ps_jenis = penyaring.jenis_kolom(ps_df)
            ps_kolom = st.multiselect("Kolom yang disaring", list(ps_jenis), key="saring_kolom",
                                      placeholder="pilih satu kolom atau lebih")
            ps_syarat = []
            for ps_k in ps_kolom:
                ps_seri = ps_df[ps_k]
                if ps_jenis[ps_k] == penyaring.ANGKA:
                    ps_bawah, ps_atas = penyaring.rentang(ps_seri)
                    if penyaring.bulat(ps_seri):
                        ps_bawah, ps_atas = int(ps_bawah), int(ps_atas)
                    if ps_bawah == ps_atas:
                        st.caption(f"{ps_k}: semua nilainya {penyaring.format_angka(ps_bawah)}, tidak perlu disaring.")
                        continue
                    ps_pilih = st.slider(f"{ps_k} (angka)", ps_bawah, ps_atas, (ps_bawah, ps_atas),
                                         key=f"saring_nilai_{ps_k}")
                    ps_syarat.append(penyaring.syarat_rentang(ps_k, *ps_pilih))
                elif ps_jenis[ps_k] == penyaring.KATEGORI:
                    ps_pilih = st.multiselect(f"{ps_k} (kategori)", penyaring.pilihan(ps_seri),
                                              key=f"saring_nilai_{ps_k}", placeholder="semua nilai")
                    if ps_pilih:
                        ps_syarat.append(penyaring.syarat_pilihan(ps_k, ps_pilih))
                else:
                    ps_kata = st.text_input(f"{ps_k} (teks)", key=f"saring_nilai_{ps_k}", placeholder="potongan kata")
                    if ps_kata.strip():
                        ps_syarat.append(penyaring.syarat_teks(ps_k, ps_kata))
            ps_hasil = penyaring.terapkan(ps_df, ps_syarat)
            st.caption(penyaring.teks_ringkasan(len(ps_df), len(ps_hasil), ps_syarat))
            if ps_syarat:
                st.dataframe(pd.DataFrame(penyaring.tabel_syarat(ps_syarat)), hide_index=True, width="stretch")
            st.dataframe(penyaring.tabel_tampil(ps_hasil), hide_index=True, width="stretch")
            if len(ps_hasil) > penyaring.MAKS_TAMPIL:
                st.caption(f"Hanya {penyaring.MAKS_TAMPIL} baris pertama yang tampil; berkas unduhannya memuat semua baris.")
            st.download_button("⬇️ Unduh hasil saringan (.csv)", penyaring.csv_hasil(ps_hasil),
                               penyaring.nama_berkas_csv(ps_berkas, ps_syarat), "text/csv", key="unduh_saringan")
    # APA: seberapa terpusat satu ukuran di segelintir kategori. MENGAPA: klasemen menunjukkan siapa yang terbesar, tetapi
    # belum menjawab apakah yang terbesar itu menguasai semuanya; diagram Pareto dan HHI menjawabnya dengan angka.
    with st.expander(konsentrasi.JUDUL):
        st.caption(konsentrasi.PENGANTAR)
        ks_tabel = muat_tabel_klasemen()
        if not ks_tabel:
            st.info(konsentrasi.TANPA_DATA)
        else:
            ks_nama = list(ks_tabel)
            ks_berkas = st.selectbox(
                "Berkas data", ks_nama, key="konsentrasi_berkas",
                index=ks_nama.index(konsentrasi.BERKAS_CONTOH) if konsentrasi.BERKAS_CONTOH in ks_nama else 0,
            )
            ks_df = ks_tabel[ks_berkas]
            ks_kategori_awal, ks_ukuran_awal, ks_angka_awal = konsentrasi.bawaan(ks_df)
            ks_opsi_kategori = klasemen.kolom_kategori(ks_df)
            ks_opsi_ukuran = [u for u in konsentrasi.UKURAN if u in klasemen.ukuran_tersedia(ks_df)]
            ks_kiri, ks_kanan = st.columns(2)
            ks_kategori = ks_kiri.selectbox("Kolom kategori", ks_opsi_kategori, key="konsentrasi_kategori",
                                            index=ks_opsi_kategori.index(ks_kategori_awal))
            ks_ukuran = ks_kanan.selectbox("Ukuran", ks_opsi_ukuran, key="konsentrasi_ukuran",
                                           index=ks_opsi_ukuran.index(ks_ukuran_awal))
            ks_angka = None
            if ks_ukuran == konsentrasi.TOTAL:
                ks_opsi_angka = klasemen.kolom_angka(ks_df)
                ks_angka = st.selectbox("Kolom angka", ks_opsi_angka, key="konsentrasi_angka",
                                        index=ks_opsi_angka.index(ks_angka_awal) if ks_angka_awal in ks_opsi_angka else 0)
            ks_target = st.radio("Target pangsa kumulatif (%)", konsentrasi.PILIHAN_TARGET, horizontal=True,
                                 key="konsentrasi_target", index=konsentrasi.PILIHAN_TARGET.index(konsentrasi.TARGET))
            try:
                ks_hasil = konsentrasi.hitung(ks_df, ks_kategori, ks_ukuran, ks_angka, ks_target)
            except ValueError as e:
                st.info(f"Konsentrasi tidak bisa dihitung: {e}.")
            else:
                st.caption(konsentrasi.teks_ringkasan(ks_hasil))
                aksesibel.tampilkan_grafik(st, "konsentrasi", konsentrasi.grafik(ks_hasil, template=TEMPLATE),
                                           deskripsi=konsentrasi.deskripsi(ks_hasil), width="stretch",
                                           key="grafik_konsentrasi")
                st.dataframe(pd.DataFrame(konsentrasi.tabel_kunci(ks_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua kategori (.csv)", konsentrasi.csv_konsentrasi(ks_hasil),
                                   "konsentrasi.csv", "text/csv", key="unduh_konsentrasi")
    # APA: klasemen kategori menurut satu ukuran. MENGAPA: "siapa yang paling besar?" adalah pertanyaan pertama pada
    # tabel apa pun, dan jawabannya tidak boleh bergantung pada pengurutan manual di spreadsheet.
    with st.expander(klasemen.JUDUL):
        st.caption(klasemen.PENGANTAR)
        kl_tabel = muat_tabel_klasemen()
        if not kl_tabel:
            st.info(klasemen.TANPA_DATA)
        else:
            kl_nama = list(kl_tabel)
            kl_berkas = st.selectbox(
                "Berkas data", kl_nama, key="klasemen_berkas",
                index=kl_nama.index(klasemen.BERKAS_CONTOH) if klasemen.BERKAS_CONTOH in kl_nama else 0,
            )
            kl_df = kl_tabel[kl_berkas]
            kl_kategori_awal, kl_ukuran_awal, kl_angka_awal = klasemen.bawaan(kl_df)
            kl_opsi_kategori = klasemen.kolom_kategori(kl_df)
            kl_opsi_ukuran = klasemen.ukuran_tersedia(kl_df)
            kl_kiri, kl_kanan = st.columns(2)
            kl_kategori = kl_kiri.selectbox("Kolom kategori", kl_opsi_kategori, key="klasemen_kategori",
                                            index=kl_opsi_kategori.index(kl_kategori_awal))
            kl_ukuran = kl_kanan.selectbox("Ukuran", kl_opsi_ukuran, key="klasemen_ukuran",
                                           index=kl_opsi_ukuran.index(kl_ukuran_awal))
            kl_angka = None
            if kl_ukuran != klasemen.BARIS:
                kl_opsi_angka = klasemen.kolom_angka(kl_df)
                kl_angka = st.selectbox("Kolom angka", kl_opsi_angka, key="klasemen_angka",
                                        index=kl_opsi_angka.index(kl_angka_awal) if kl_angka_awal in kl_opsi_angka else 0)
            kl_kiri, kl_kanan = st.columns(2)
            kl_n = kl_kiri.radio("Tampilkan", klasemen.PILIHAN_N, horizontal=True, key="klasemen_n",
                                 index=klasemen.PILIHAN_N.index(klasemen.N_BAWAAN))
            kl_arah = kl_kanan.radio("Urutan", klasemen.ARAH, horizontal=True, key="klasemen_arah")
            kl_hasil = klasemen.susun(kl_df, kl_kategori, kl_ukuran, kl_angka, kl_n, kl_arah)
            st.caption(klasemen.teks_ringkasan(kl_hasil))
            if kl_hasil.baris:
                aksesibel.tampilkan_grafik(st, "klasemen", klasemen.grafik(kl_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_klasemen")
                st.dataframe(pd.DataFrame(klasemen.tabel_klasemen(kl_hasil)), hide_index=True, width="stretch")
    # APA: naik turunnya satu ukuran dari periode pertama sampai terakhir. MENGAPA: membandingkan dua periode bisa
    # menyesatkan kalau salah satunya kebetulan ekstrem; di sini kelihatan juga jeda data dan periode yang belum penuh.
    with st.expander(tren_periode.JUDUL):
        st.caption(tren_periode.PENGANTAR)
        tp_tabel = muat_tabel_periode()
        if not tp_tabel:
            st.info(tren_periode.TANPA_DATA)
        else:
            tp_nama = list(tp_tabel)
            tp_berkas = st.selectbox(
                "Berkas data", tp_nama, key="tren_berkas",
                index=tp_nama.index(tren_periode.BERKAS_CONTOH) if tren_periode.BERKAS_CONTOH in tp_nama else 0,
            )
            tp_df = tp_tabel[tp_berkas]
            tp_jenis = dua_periode.kolom_waktu(tp_df)
            tp_ukuran_awal, tp_angka_awal = tren_periode.bawaan(tp_df)
            tp_kiri, tp_kanan = st.columns(2)
            tp_waktu = tp_kiri.selectbox("Kolom waktu", list(tp_jenis), key="tren_waktu")
            tp_opsi_ukuran = tren_periode.ukuran_tersedia(tp_df)
            tp_ukuran = tp_kanan.selectbox("Ukuran", tp_opsi_ukuran, key="tren_ukuran",
                                           index=tp_opsi_ukuran.index(tp_ukuran_awal))
            tp_angka = None
            if tp_ukuran != tren_periode.BARIS:
                tp_opsi_angka = dua_periode.kolom_angka(tp_df)
                tp_angka = st.selectbox("Kolom angka", tp_opsi_angka, key="tren_angka",
                                        index=tp_opsi_angka.index(tp_angka_awal) if tp_angka_awal in tp_opsi_angka else 0)
            tp_kelompok, tp_isi = tren_periode.KELOMPOK_BAWAAN.get(tp_berkas, (tren_periode.SEMUA, None))
            tp_opsi_kelompok = [tren_periode.SEMUA, *klasemen.kolom_kategori(tp_df)]
            tp_kiri, tp_kanan = st.columns(2)
            tp_kelompok = tp_kiri.selectbox("Persempit menurut", tp_opsi_kelompok, key="tren_kelompok",
                                            index=tp_opsi_kelompok.index(tp_kelompok))
            if tp_kelompok != tren_periode.SEMUA:
                tp_opsi_isi = tren_periode.nilai_kelompok(tp_df, tp_kelompok)
                tp_isi = tp_kanan.selectbox("Hanya", tp_opsi_isi, key="tren_isi",
                                            index=tp_opsi_isi.index(tp_isi) if tp_isi in tp_opsi_isi else 0)
                tp_df = tren_periode.pilih_kelompok(tp_df, tp_kelompok, tp_isi)
            tp_satuan_awal = dua_periode.satuan_bawaan(dua_periode.ke_waktu(tp_df[tp_waktu], tp_jenis[tp_waktu]),
                                                       tp_jenis[tp_waktu])
            tp_opsi_satuan = tren_periode.satuan_tersedia(tp_jenis[tp_waktu])
            tp_kiri, tp_kanan = st.columns(2)
            tp_satuan = tp_kiri.radio("Satuan periode", tp_opsi_satuan, horizontal=True, key="tren_satuan",
                                      index=tp_opsi_satuan.index(tp_satuan_awal))
            tp_jendela = tp_kanan.radio("Rata-rata bergerak (periode)", tren_periode.PILIHAN_JENDELA, horizontal=True,
                                        key="tren_jendela", index=tren_periode.PILIHAN_JENDELA.index(tren_periode.JENDELA),
                                        help="1 berarti tanpa rata-rata bergerak")
            try:
                tp_hasil = tren_periode.susun(tp_df, tp_waktu, tp_satuan, tp_ukuran, tp_angka, tp_jendela)
            except ValueError as e:
                st.info(f"Tren tidak bisa dihitung: {e}.")
            else:
                st.caption(tren_periode.teks_ringkasan(tp_hasil))
                aksesibel.tampilkan_grafik(st, "tren_periode", tren_periode.grafik(tp_hasil, template=TEMPLATE),
                                           deskripsi=tren_periode.deskripsi(tp_hasil), width="stretch",
                                           key="grafik_tren_periode")
                st.dataframe(pd.DataFrame(tren_periode.tabel_tren(tp_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua periode (.csv)", tren_periode.csv_tren(tp_hasil),
                                   "tren_per_periode.csv", "text/csv", key="unduh_tren")
    # APA: dua periode dari satu berkas data berdampingan. MENGAPA: pertanyaan "dibanding periode sebelumnya naik
    # atau turun?" bisa dijawab langsung dari data yang ada, tanpa mengunduh dan mengolahnya di spreadsheet.
    with st.expander(dua_periode.JUDUL):
        st.caption(dua_periode.PENGANTAR)
        bp_tabel = muat_tabel_periode()
        if not bp_tabel:
            st.info(dua_periode.TANPA_DATA)
        else:
            bp_nama = list(bp_tabel)
            bp_berkas = st.selectbox(
                "Berkas data", bp_nama, key="periode_berkas",
                index=bp_nama.index(dua_periode.BERKAS_CONTOH) if dua_periode.BERKAS_CONTOH in bp_nama else 0,
            )
            bp_df = bp_tabel[bp_berkas]
            bp_jenis = dua_periode.kolom_waktu(bp_df)
            bp_kolom = st.selectbox("Kolom waktu", list(bp_jenis), key="periode_kolom")
            bp_waktu = dua_periode.ke_waktu(bp_df[bp_kolom], bp_jenis[bp_kolom])
            bp_satuan = st.radio(
                "Satuan periode", dua_periode.SATUAN, horizontal=True, key="periode_satuan",
                index=dua_periode.SATUAN.index(dua_periode.satuan_bawaan(bp_waktu, bp_jenis[bp_kolom])),
            )
            bp_daftar = dua_periode.daftar_periode(bp_waktu, bp_satuan)
            bp_bawaan = dua_periode.periode_bawaan(bp_daftar)
            if bp_bawaan is None:
                st.info(dua_periode.TANPA_DATA)
            else:
                bp_label = [p.label for p in bp_daftar]
                bp_kiri, bp_kanan = st.columns(2)
                bp_a = dua_periode.cari_periode(bp_daftar, bp_kiri.selectbox(
                    "Periode A", bp_label, index=bp_label.index(bp_bawaan[0].label), key="periode_a"))
                bp_b = dua_periode.cari_periode(bp_daftar, bp_kanan.selectbox(
                    "Periode B", bp_label, index=bp_label.index(bp_bawaan[1].label), key="periode_b"))
                bp_baris = dua_periode.bandingkan(bp_df, bp_kolom, bp_a, bp_b)
                st.caption(dua_periode.teks_ringkasan(bp_baris, bp_a.label, bp_b.label))
                st.dataframe(pd.DataFrame(dua_periode.tabel_banding(bp_baris, bp_a.label, bp_b.label)),
                             hide_index=True, width="stretch")
    # APA: satu kotak pencarian untuk semua berkas data. MENGAPA: pertanyaan "kata ini ada di berkas mana?" tidak perlu
    # membuka berkas satu per satu.
    with st.expander(pencarian.JUDUL):
        st.caption(pencarian.PENGANTAR)
        kata_cari = st.text_input("Kata kunci", placeholder=f"contoh: {pencarian.CONTOH}", key="cari_data")
        if kata_cari.strip():
            tabel_cari = muat_tabel_pencarian()
            hasil_cari = pencarian.cari(tabel_cari, kata_cari)
            (st.success if hasil_cari else st.info)(pencarian.teks_ringkasan(hasil_cari, kata_cari, len(tabel_cari)))
            if hasil_cari:
                st.dataframe(pd.DataFrame(pencarian.tabel_hasil(hasil_cari)), hide_index=True, width="stretch")
                for cocokan in hasil_cari:
                    st.markdown(pencarian.contoh_markdown(cocokan, kata_cari))
    with st.expander(cuplikan.JUDUL):
        st.caption(cuplikan.PENGANTAR)
        cuplikan_lama = cuplikan.muat_cuplikan()
        if cuplikan_lama is None:
            st.info(cuplikan.TANPA_CUPLIKAN)
        else:
            daftar_perubahan = cuplikan.bandingkan(cuplikan_lama, cuplikan.buat_cuplikan())
            pesan = st.warning if cuplikan.ada_perubahan(daftar_perubahan) else st.success
            pesan(cuplikan.teks_ringkasan(daftar_perubahan, cuplikan_lama.get("dibuat")))
            st.dataframe(pd.DataFrame(cuplikan.tabel_perubahan(daftar_perubahan)), hide_index=True, width="stretch")

    # APA: kolom dari satu berkas data ditambahkan ke berkas lain lewat kode yang sama. MENGAPA: datanya terpecah ke
    # beberapa berkas, dan menggabungkannya di spreadsheet mudah menghilangkan atau melipatgandakan baris diam-diam.
    with st.expander(gabung_berkas.JUDUL):
        st.caption(gabung_berkas.PENGANTAR)
        gb_nama = list(muat_tabel_cetak(paket_data.tanda_isi()))
        if len(gb_nama) < 2:
            st.info(gabung_berkas.TANPA_DATA)
        else:
            gb_atas_kiri, gb_atas_kanan = st.columns(2)
            gb_utama = gb_atas_kiri.selectbox("Berkas utama", gb_nama, key="gabung_utama",
                                              index=gb_nama.index(gabung_berkas.BERKAS_KIRI))
            gb_opsi = [n for n in gb_nama if n != gb_utama]
            gb_pelengkap = gb_atas_kanan.selectbox(
                "Berkas pelengkap", gb_opsi, key="gabung_pelengkap",
                index=gb_opsi.index(gabung_berkas.BERKAS_KANAN) if gabung_berkas.BERKAS_KANAN in gb_opsi else 0,
            )
            gb_saran = {k.label: k for k in saran_kunci_gabung(paket_data.tanda_isi(), gb_utama, gb_pelengkap)}
            if not gb_saran:
                st.info(gabung_berkas.TANPA_KUNCI)
            else:
                gb_kunci = gb_saran[st.selectbox("Kolom yang dicocokkan (utama = pelengkap)", list(gb_saran),
                                                 key="gabung_kunci")]
                gb_cara = st.radio("Baris yang disimpan", gabung_berkas.CARA, horizontal=True, key="gabung_cara")
                try:
                    gb_hasil, gb_csv = susun_gabungan(paket_data.tanda_isi(), gb_utama, gb_pelengkap, gb_kunci.kiri,
                                                      gb_kunci.kanan, gb_cara)
                except ValueError as e:
                    st.info(f"Kedua berkas tidak bisa digabung: {e}.")
                else:
                    st.caption(gabung_berkas.teks_ringkasan(gb_hasil))
                    st.dataframe(gb_hasil.tabel.head(gabung_berkas.MAKS_TAMPIL), hide_index=True, width="stretch")
                    st.download_button("⬇️ Unduh hasil gabungan (.csv)", gb_csv,
                                       gabung_berkas.nama_berkas_csv(gb_utama, gb_pelengkap), "text/csv",
                                       key="unduh_gabungan")

    # APA: satu berkas data sebagai halaman HTML A4 yang siap dicetak. MENGAPA: mencetak aplikasinya langsung ikut
    # membawa menu dan tombol, dan tabelnya terpotong di tepi layar.
    with st.expander(halaman_cetak.JUDUL):
        st.caption(halaman_cetak.PENGANTAR)
        tabel_cetak = muat_tabel_cetak(paket_data.tanda_isi())
        if not tabel_cetak:
            st.info(halaman_cetak.TANPA_DATA)
        else:
            hc_nama = list(tabel_cetak)
            hc_berkas = st.selectbox(
                "Berkas data", hc_nama, key="cetak_berkas",
                index=hc_nama.index(halaman_cetak.BERKAS_CONTOH) if halaman_cetak.BERKAS_CONTOH in hc_nama else 0,
            )
            hc_df = tabel_cetak[hc_berkas]
            hc_kolom = st.multiselect("Kolom yang dicetak", list(hc_df.columns), halaman_cetak.kolom_bawaan(hc_df),
                                      key="cetak_kolom")
            hc_baris = st.radio("Baris pertama yang dicetak", halaman_cetak.PILIHAN_BARIS, horizontal=True,
                                index=halaman_cetak.PILIHAN_BARIS.index(halaman_cetak.BARIS_BAWAAN), key="cetak_baris")
            try:
                hc_cetak = halaman_cetak.siapkan(hc_df, hc_kolom, hc_baris)
            except ValueError as e:
                st.info(f"Halaman belum bisa dibuat: {e}.")
            else:
                st.caption(halaman_cetak.teks_ringkasan(hc_df, hc_cetak))
                st.download_button("⬇️ Unduh halaman cetak (.html)",
                                   susun_halaman_cetak(paket_data.tanda_isi(), hc_berkas, tuple(hc_kolom), hc_baris,
                                                       sitasi.hari_ini()),
                                   halaman_cetak.nama_berkas_html(hc_berkas), "text/html", key="unduh_cetak")

    # APA: semua berkas tabel di data/ dalam satu buku kerja Excel, satu lembar per berkas plus lembar Daftar isi.
    # MENGAPA: banyak orang lebih nyaman mengolah angka di spreadsheet daripada membuka belasan CSV satu per satu.
    with st.expander(ekspor_excel.JUDUL):
        st.caption(ekspor_excel.PENGANTAR)
        daftar_excel, buku_excel = muat_ekspor_excel(paket_data.tanda_isi())
        st.caption(ekspor_excel.teks_ringkasan(daftar_excel))
        if daftar_excel:
            st.dataframe(ekspor_excel.tabel_daftar(daftar_excel), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua tabel (.xlsx)", buku_excel, ekspor_excel.nama_berkas_excel(),
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="unduh_excel")

    # APA: semua berkas data plus kamus, sumber, sitasi, dan lisensi dalam satu ZIP. MENGAPA: orang yang ingin
    # mengolah ulang angkanya cukup mengunduh sekali, lalu bisa mengecek keasliannya lewat MANIFEST.csv.
    with st.expander(paket_data.JUDUL):
        st.caption(paket_data.PENGANTAR)
        isi_paket, zip_paket = muat_paket_data(paket_data.tanda_isi())
        st.caption(paket_data.teks_ringkasan(isi_paket))
        st.dataframe(pd.DataFrame(paket_data.tabel_isi(isi_paket)), hide_index=True, width="stretch")
        if isi_paket:
            st.download_button("⬇️ Unduh paket data (.zip)", zip_paket, paket_data.nama_berkas_zip(), "application/zip",
                               key="unduh_paket_data")

    # APA: glosarium yang bisa dicari. MENGAPA: banyak singkatan teknis; pembaca baru bisa langsung mencari artinya.
    with st.expander(sitasi.JUDUL):
        st.markdown(sitasi.PENGANTAR)
        gaya_sitasi = st.radio("Gaya kutipan", sitasi.GAYA, horizontal=True, key="gaya_sitasi")
        tanggal_akses = sitasi.hari_ini()
        st.code(sitasi.sitasi_proyek(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.markdown("**Sumber data asli**")
        st.dataframe(pd.DataFrame(sitasi.tabel_sumber()), hide_index=True, width="stretch",
                     column_config={"Tautan": st.column_config.LinkColumn("Tautan")})
        st.code(sitasi.sitasi_sumber(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.download_button("⬇️ Unduh semua kutipan (.bib)", sitasi.berkas_bib(tanggal_akses),
                           sitasi.nama_berkas_bib(), "application/x-bibtex", key="unduh_bib")
    with st.expander("💡 Semua tips"):
        st.caption("Tips yang sama tampil bergiliran di atas setiap tab, satu per hari.")
        st.markdown(panduan.tips_markdown(LABEL_TAB))
    with st.expander("📖 Glosarium istilah"):
        kueri_istilah = st.text_input("Cari istilah", placeholder="contoh: landing station", key="cari_istilah")
        hasil_istilah = glosarium.cari_istilah(kueri_istilah)
        if not hasil_istilah:
            st.caption("Istilah tidak ditemukan. Coba kata lain.")
        for istilah, arti in hasil_istilah:
            st.markdown(f"**{istilah}**: {arti}")

    st.subheader("Bagaimana aplikasi ini bekerja")
    st.code(
        """
Submarine Cable Map API  ──►  scripts/bangun_data.py  ──►  data/kabel.csv, landing_station.csv,
(713 kabel, 1.928 titik)      saring Indonesia + kawasan     kabel_landing.csv, kabel_geo.json
                                                                        │
                                       src/wilayah.py  (lat/lon → 7 wilayah)
                                                                        │
            src/skenario.py ─ pilih kabel (manual / stasiun / negara / kotak laut: Liang-Barsky)
                                                                        │
            src/jaringan.py ─ graf landing station + sisi kabel + sisi darat (haversine < radius)
                              hapus kabel putus → komponen terhubung → status per landing station
                                                                        │
                                                        app.py ─ peta, metrik, tabel, sankey
""",
        language="text",
    )
    st.markdown(
        """
| Modul | Yang dilakukan |
|---|---|
| `scripts/bangun_data.py` | Unduh daftar kabel, detail per kabel, dan geometri dari API publik; saring yang mendarat di Indonesia atau melintas kotak perairan Indonesia; simpan CSV/GeoJSON ringkas |
| `src/muat_data.py` | Baca CSV/JSON dengan tipe yang benar; pencarian kabel ↔ landing station |
| `src/wilayah.py` | Aturan kotak lintang-bujur untuk tujuh wilayah besar |
| `src/skenario.py` | Empat cara memilih kabel yang diputus, termasuk uji ruas garis vs persegi (Liang-Barsky) |
| `src/jaringan.py` | Graf networkx: simpul landing station, sisi kabel (clique per kabel) + sisi darat; simulasi, status, ringkasan wilayah, gateway, linimasa |
| `app.py` | UI Streamlit: sidebar, peta Plotly (`Scattermap`), metrik, sankey, tabel, learning mode |

**Definisi yang dipakai**

- **Kabel internasional**: minimal satu landing station di Indonesia dan minimal satu di luar negeri.
- **Kabel domestik**: semua landing station di Indonesia.
- **Kabel kawasan**: tidak mendarat di Indonesia tetapi lintasannya melewati kotak 94-142° BT, 12° LS-8° LU. Hanya untuk konteks peta; tidak masuk graf.
- **Aktif**: `is_planned = false` menurut Submarine Cable Map (sudah RFS). Kabel dengan RFS akhir 2025 atau 2026 yang sudah ditandai aktif ikut dihitung aktif.
- **Pintu keluar internasional**: jumlah kabel internasional berbeda yang bisa dicapai dari suatu landing station lewat rantai kabel dan sambungan darat.

Pengujian: `python -m pytest tests/ -v` (59 tes, tanpa internet) mencakup graf mainan sembilan simpul, aturan status,
geometri kotak, pembagian wilayah, dan konsistensi data asli.
"""
    )
    if mode_belajar:
        with st.expander("🎓 Mengapa Streamlit menghitung ulang semuanya?"):
            st.markdown(
                """
Setiap kali kamu mengubah widget, Streamlit menjalankan `app.py` dari atas ke bawah. Yang mahal (membaca CSV dan
GeoJSON) dibungkus `@st.cache_resource` sehingga hanya terjadi sekali per proses. Simulasi graf sendiri hanya
membutuhkan ±50 ms untuk 361 simpul dan ±2.000 sisi, jadi tidak perlu di-cache: lebih sederhana dan selalu segar.

```python
@st.cache_resource(show_spinner="Memuat data kabel...")
def muat():
    return muat_data.muat_semua(), muat_data.muat_data_center()
```
Aturan praktis: cache yang lambat dan tidak bergantung pada widget; biarkan yang cepat dihitung ulang.
"""
            )
