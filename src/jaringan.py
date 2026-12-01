"""
src/jaringan.py - jaringan kabel sebagai graf, dan simulasi kabel putus
=======================================================================
Model yang dipakai sengaja sederhana supaya bisa dihitung ulang dalam sepersekian detik
dan mudah dijelaskan:

  * Simpul  = landing station (di Indonesia maupun luar negeri).
  * Sisi    = sebuah kabel menghubungkan SEMUA landing station-nya satu sama lain.
              Satu kabel dengan 5 landing station menjadi 10 sisi, masing-masing diberi label
              id kabel. Beberapa kabel yang menghubungkan dua kota yang sama berbagi satu sisi
              dengan beberapa label.
  * Putus   = kabel dianggap mati seluruhnya (semua sisinya hilang). Kenyataannya kabel bisa
              putus di satu segmen saja, tetapi data publik tidak menyimpan topologi segmen.
  * Darat   = dua landing station di negara yang sama dan berjarak kurang dari `radius_darat_km`
              (bawaan 60 km: Jakarta-Ancol-Tanjung Pakis, Batam-Nongsa, Manado-Kauditan, dsb.)
              dianggap tersambung lewat serat optik darat. Sisi ini tidak pernah ikut putus.

Dengan graf ini kita bisa menjawab untuk setiap landing station Indonesia:
  1. Berapa kabel yang masih mendarat di sana?
  2. Masih ada jalur (lewat kabel apa pun, termasuk domestik) ke landing station luar negeri?
  3. Berapa "pintu keluar" internasional yang masih bisa dijangkau dari sana?

Yang TIDAK dimodelkan: kapasitas (Tbps) tiap kabel, lalu lintas sebenarnya, jaringan serat
darat di dalam pulau, perbatasan darat (Kalimantan-Malaysia, Papua-PNG), dan satelit.
Lihat docs/BELAJAR.md bagian "Batas model".
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from itertools import combinations

import networkx as nx
import pandas as pd

from .muat_data import Data

STATUS = ["Gelap total", "Terputus dari dunia", "Hidup lewat darat", "Rentan (1 kabel tersisa)", "Kehilangan jalur", "Aman"]
WARNA_STATUS = {
    "Gelap total": "#ff2d55",
    "Terputus dari dunia": "#ff7a1a",
    "Hidup lewat darat": "#c084fc",
    "Rentan (1 kabel tersisa)": "#ffd23f",
    "Kehilangan jalur": "#9ad1ff",
    "Aman": "#3fd0a4",
}
PENJELASAN_STATUS = {
    "Gelap total": "Semua kabel lautnya putus dan tidak ada landing station tetangga (jalur darat) yang bisa menolong.",
    "Terputus dari dunia": "Masih punya sambungan, tetapi seluruh kelompoknya tidak lagi punya jalur ke landing station luar negeri.",
    "Hidup lewat darat": "Semua kabel lautnya putus; hanya tersambung lewat landing station tetangga dalam radius darat.",
    "Rentan (1 kabel tersisa)": "Masih tersambung ke dunia, tetapi hanya satu kabel laut yang tersisa; satu gangguan lagi memutusnya.",
    "Kehilangan jalur": "Kehilangan satu atau lebih kabel, tetapi masih punya dua kabel atau lebih dan jalur ke dunia.",
    "Aman": "Tidak ada kabel yang hilang di landing station ini.",
}
URUTAN_KEPARAHAN = {s: i for i, s in enumerate(STATUS)}


def _peta_nama_kabel(kabel: pd.DataFrame) -> dict[str, str]:
    """id -> nama kabel. Nama kosong diganti id-nya, karena NaN membuat sorted()/join() gagal."""
    nama = kabel["nama"].where(kabel["nama"].notna() & (kabel["nama"].astype(str).str.strip() != ""), kabel["id"])
    return dict(zip(kabel["id"], nama.astype(str)))


def kabel_aktif(data: Data, sertakan_rencana: bool = False) -> pd.DataFrame:
    """Kabel yang dihitung dalam graf: yang mendarat di Indonesia (domestik + internasional), aktif
    kecuali diminta ikut menyertakan rencana. Kabel kawasan (transit) tidak masuk graf karena
    tidak menyentuh Indonesia."""
    k = data.kabel[data.kabel["kategori"].isin(["domestik", "internasional"])]
    if not sertakan_rencana:
        k = k[k["status"] == "aktif"]
    return k


RADIUS_DARAT_KM = 60.0


def _himpunan_id(putus: Iterable[str]) -> set[str]:
    """Satu id kabel yang dikirim sebagai string jangan sampai dipecah jadi huruf-hurufnya oleh set()."""
    if isinstance(putus, str):
        putus = [putus]
    # Id dari input manual (" int-1 ") dirapikan seperti id di tabel; None/teks kosong bukan kabel.
    return {p.strip() if isinstance(p, str) else p for p in putus} - {None, ""}


def jarak_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Jarak lingkaran besar (haversine) dalam km; cukup akurat untuk puluhan-ratusan km."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dlmb = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def pasangan_darat(landing: pd.DataFrame, radius_km: float) -> list[tuple[str, str]]:
    """Pasangan landing station senegara yang berjarak < radius_km (dianggap tersambung lewat darat)."""
    if radius_km <= 0:
        return []
    hasil = []
    # Landing yang tercatat dua kali tidak boleh dipasangkan dengan dirinya sendiri (sisi ke diri sendiri).
    titik = landing.dropna(subset=["lat", "lon"]).drop_duplicates("id")
    for _, grup in titik.groupby("negara"):
        baris = list(grup[["id", "lat", "lon"]].itertuples(index=False))
        for (a, la1, lo1), (b, la2, lo2) in combinations(baris, 2):
            if jarak_km(la1, lo1, la2, lo2) < radius_km:
                hasil.append((a, b))
    return hasil


def bangun_graf(data: Data, putus: Iterable[str] = (), sertakan_rencana: bool = False,
                radius_darat_km: float = RADIUS_DARAT_KM) -> nx.Graph:
    """Bangun graf landing station dari semua kabel yang dihitung, minus kabel yang diputus,
    ditambah sisi "darat" antar landing station yang berdekatan."""
    putus = _himpunan_id(putus)
    kabel = kabel_aktif(data, sertakan_rencana)
    negara = data.landing.set_index("id")["negara"].to_dict()
    G = nx.Graph()
    for lid, neg in negara.items():
        G.add_node(lid, negara=neg)
    for a, b in pasangan_darat(data.landing, radius_darat_km):
        G.add_edge(a, b, kabel=set(), darat=True)
    relasi = data.relasi[data.relasi["id_kabel"].isin(kabel["id"])]
    for id_kabel, grup in relasi.groupby("id_kabel"):
        if id_kabel in putus:
            continue
        # Landing yang tercatat dua kali di satu kabel tidak boleh jadi sisi ke dirinya sendiri, dan landing
        # yang tidak ada di tabel landing dilewati (simpul tanpa atribut negara membuat analisis komponen error).
        simpul = [lid for lid in dict.fromkeys(grup.sort_values("urutan")["id_landing"]) if lid in negara]
        for a, b in combinations(simpul, 2):
            if G.has_edge(a, b):
                G[a][b]["kabel"].add(id_kabel)
            else:
                G.add_edge(a, b, kabel={id_kabel})
    return G


def _luar_negeri(negara) -> bool:
    return isinstance(negara, str) and negara.strip() not in ("", "Indonesia")


def _komponen_internasional(G: nx.Graph) -> dict[str, bool]:
    """Untuk setiap simpul: apakah komponen terhubungnya memuat simpul luar negeri?"""
    hasil = {}
    for komp in nx.connected_components(G):
        # Negara kosong (NaN) bukan berarti luar negeri; dulu NaN != "Indonesia" membuat pulau
        # yang terisolasi terlihat masih punya jalur ke dunia.
        ada_asing = any(_luar_negeri(G.nodes[n]["negara"]) for n in komp)
        for n in komp:
            hasil[n] = ada_asing
    return hasil


def _pintu_keluar(G: nx.Graph, kabel_internasional: set[str]) -> dict[str, int]:
    """Jumlah kabel internasional berbeda yang bisa dicapai dari komponen setiap simpul."""
    hasil = {}
    for komp in nx.connected_components(G):
        kabel_komp: set[str] = set()
        for a, b, atr in G.subgraph(komp).edges(data=True):
            kabel_komp |= atr["kabel"] & kabel_internasional
        for n in komp:
            hasil[n] = len(kabel_komp)
    return hasil


def tentukan_status(n_awal: int, n_sisa: int, int_awal: bool, int_sisa: bool) -> str:
    """Aturan label untuk satu landing station setelah pemutusan."""
    if n_awal == 0:
        return "Aman"                      # tidak punya kabel sejak awal (hanya di kabel rencana)
    if n_sisa == 0 and not int_sisa:
        return "Gelap total"
    if int_awal and not int_sisa:
        return "Terputus dari dunia"
    if n_sisa == 0:
        return "Hidup lewat darat"
    if n_sisa < n_awal and n_sisa == 1:
        return "Rentan (1 kabel tersisa)"
    if n_sisa < n_awal:
        return "Kehilangan jalur"
    return "Aman"


def simulasi(data: Data, putus: Iterable[str], sertakan_rencana: bool = False,
             radius_darat_km: float = RADIUS_DARAT_KM) -> pd.DataFrame:
    """
    Bandingkan keadaan sebelum dan sesudah kabel-kabel `putus` dimatikan.

    Mengembalikan satu baris per landing station INDONESIA dengan kolom:
      id, nama, kota, wilayah, lat, lon,
      n_kabel_awal, n_kabel_sisa, kabel_hilang (nama kabel, dipisah '; '),
      internasional_awal, internasional_sisa (bool: masih ada jalur ke luar negeri),
      pintu_awal, pintu_sisa (jumlah kabel internasional yang terjangkau),
      status (salah satu dari STATUS).
    """
    putus = _himpunan_id(putus)
    kabel = kabel_aktif(data, sertakan_rencana)
    kabel_int = set(kabel.loc[kabel["kategori"] == "internasional", "id"])
    nama_kabel = _peta_nama_kabel(kabel)

    G0 = bangun_graf(data, (), sertakan_rencana, radius_darat_km)
    G1 = bangun_graf(data, putus, sertakan_rencana, radius_darat_km)
    int0, int1 = _komponen_internasional(G0), _komponen_internasional(G1)
    pintu0, pintu1 = _pintu_keluar(G0, kabel_int), _pintu_keluar(G1, kabel_int)

    relasi = data.relasi[data.relasi["id_kabel"].isin(kabel["id"])]
    per_landing = relasi.groupby("id_landing")["id_kabel"].apply(set).to_dict()

    baris = []
    idn = data.landing[data.landing["negara"] == "Indonesia"]
    for r in idn.itertuples():
        semua = per_landing.get(r.id, set())
        hilang = semua & putus
        sisa = semua - putus
        baris.append(
            {
                "id": r.id, "nama": r.nama, "kota": r.kota, "wilayah": r.wilayah, "lat": r.lat, "lon": r.lon,
                "n_kabel_awal": len(semua), "n_kabel_sisa": len(sisa),
                "kabel_hilang": "; ".join(sorted(nama_kabel.get(k, k) for k in hilang)),
                "internasional_awal": bool(int0.get(r.id, False)),
                "internasional_sisa": bool(int1.get(r.id, False)),
                "pintu_awal": pintu0.get(r.id, 0),
                "pintu_sisa": pintu1.get(r.id, 0),
            }
        )
    # Kolom ditulis eksplisit supaya data tanpa landing Indonesia tetap menghasilkan tabel kosong yang utuh.
    kolom = ["id", "nama", "kota", "wilayah", "lat", "lon", "n_kabel_awal", "n_kabel_sisa", "kabel_hilang",
             "internasional_awal", "internasional_sisa", "pintu_awal", "pintu_sisa"]
    df = pd.DataFrame(baris, columns=kolom)
    df["status"] = [
        tentukan_status(a, s, ia, is_) for a, s, ia, is_ in
        zip(df["n_kabel_awal"], df["n_kabel_sisa"], df["internasional_awal"], df["internasional_sisa"])
    ]
    df["status"] = pd.Categorical(df["status"], categories=STATUS, ordered=True)
    return df.sort_values(["status", "n_kabel_sisa", "nama"]).reset_index(drop=True)


def ringkas_wilayah(hasil: pd.DataFrame) -> pd.DataFrame:
    """Agregasi hasil simulasi per wilayah: jumlah landing station per status dan persen terdampak."""
    aktif = hasil[hasil["n_kabel_awal"] > 0].copy()
    # Landing tanpa wilayah (koordinat kosong) dikumpulkan di satu baris berlabel, bukan baris tanpa nama.
    aktif["wilayah"] = aktif["wilayah"].fillna("").replace("", "Tidak diketahui")
    tabel = pd.crosstab(aktif["wilayah"], aktif["status"], dropna=False).reindex(columns=STATUS, fill_value=0)
    tabel["Total"] = tabel.sum(axis=1)
    tabel["Terdampak"] = tabel["Total"] - tabel["Aman"]
    tabel["% terdampak"] = (100 * tabel["Terdampak"] / tabel["Total"]).round(0).astype(int)
    tabel["Terputus / gelap"] = tabel["Gelap total"] + tabel["Terputus dari dunia"] + tabel["Hidup lewat darat"]
    return tabel.sort_values(["Terputus / gelap", "Terdampak"], ascending=False)


def ringkas_angka(hasil: pd.DataFrame) -> dict:
    """Angka-angka besar untuk kartu metrik."""
    aktif = hasil[hasil["n_kabel_awal"] > 0]
    return {
        "n_landing": len(aktif),
        "gelap": int((aktif["status"] == "Gelap total").sum()),
        "terputus": int((aktif["status"] == "Terputus dari dunia").sum()),
        "darat": int((aktif["status"] == "Hidup lewat darat").sum()),
        "rentan": int((aktif["status"] == "Rentan (1 kabel tersisa)").sum()),
        "kehilangan": int((aktif["status"] == "Kehilangan jalur").sum()),
        "aman": int((aktif["status"] == "Aman").sum()),
        "pintu_awal": int(aktif["pintu_awal"].max()) if len(aktif) else 0,
        "pintu_sisa": int(aktif["pintu_sisa"].max()) if len(aktif) else 0,
    }


def gateway_luar_negeri(data: Data, sertakan_rencana: bool = False) -> pd.DataFrame:
    """
    Negara tujuan kabel internasional Indonesia: berapa kabel mendarat di masing-masing negara.
    Satu kabel bisa dihitung di beberapa negara (misalnya Bifrost: Singapura, Filipina, Guam, AS).
    """
    kabel = kabel_aktif(data, sertakan_rencana)
    kabel = kabel[kabel["kategori"] == "internasional"]
    negara_landing = data.landing.set_index("id")["negara"].to_dict()
    rel = data.relasi[data.relasi["id_kabel"].isin(kabel["id"])].copy()
    rel["negara"] = rel["id_landing"].map(negara_landing)
    # Negara kosong bukan gerbang luar negeri; dulu "" muncul sebagai baris tanpa nama di tabel gateway.
    rel = rel[rel["negara"].map(_luar_negeri)].drop_duplicates(["id_kabel", "negara"])
    nama = _peta_nama_kabel(kabel)
    tabel = (
        rel.groupby("negara")["id_kabel"]
        .agg(n_kabel="nunique", kabel=lambda s: "; ".join(sorted(nama.get(k, k) for k in s)))
        .reset_index()
        # Negara dengan jumlah kabel sama diurutkan abjad supaya tabel & grafik tidak acak.
        .sort_values(["n_kabel", "negara"], ascending=[False, True], kind="mergesort")
        .reset_index(drop=True)
    )
    tabel["persen"] = (100 * tabel["n_kabel"] / len(kabel)).round(0).astype(int)
    return tabel


def kabel_per_tahun(data: Data) -> pd.DataFrame:
    """Jumlah kabel (yang mendarat di Indonesia) menurut tahun siap pakai, aktif dan rencana."""
    k = data.kabel[data.kabel["kategori"].isin(["domestik", "internasional"])].dropna(subset=["tahun_rfs"])
    t = k.groupby(["tahun_rfs", "kategori", "status"]).size().reset_index(name="jumlah")
    t["tahun_rfs"] = t["tahun_rfs"].astype(int)
    return t.sort_values("tahun_rfs")


def kabel_kritis(data: Data, sertakan_rencana: bool = False, radius_darat_km: float = RADIUS_DARAT_KM,
                 teratas: int | None = 10) -> pd.DataFrame:
    """Peringkat kabel menurut dampak bila HANYA kabel itu yang putus (single point of failure).

    Untuk tiap kabel aktif dijalankan `simulasi`, lalu dihitung berapa landing station Indonesia yang
    terputus dari dunia (gelap total + terputus + hidup lewat darat) dan berapa yang jadi rentan.
    Urut dari yang paling banyak terputus; seri diurutkan menurut nama kabel.
    """
    kabel = kabel_aktif(data, sertakan_rencana)
    nama = _peta_nama_kabel(kabel)
    kategori = kabel.set_index("id")["kategori"].to_dict()
    baris = []
    for id_kabel in kabel["id"]:
        hasil = simulasi(data, [id_kabel], sertakan_rencana, radius_darat_km)
        status = hasil.loc[hasil["n_kabel_awal"] > 0, "status"].astype(str)
        baris.append({
            "id": id_kabel,
            "nama": nama.get(id_kabel, id_kabel),
            "kategori": kategori.get(id_kabel, ""),
            "terputus": int(status.isin(["Gelap total", "Terputus dari dunia", "Hidup lewat darat"]).sum()),
            "gelap_total": int((status == "Gelap total").sum()),
            "rentan": int((status == "Rentan (1 kabel tersisa)").sum()),
        })
    tabel = pd.DataFrame(baris, columns=["id", "nama", "kategori", "terputus", "gelap_total", "rentan"])
    tabel = tabel.sort_values(["terputus", "rentan", "nama"], ascending=[False, False, True], kind="mergesort")
    tabel = tabel.reset_index(drop=True)
    return tabel if teratas is None else tabel.head(max(teratas, 0))


def _pisah_pemilik(teks) -> list[str]:
    """ "A, B (PT B, Tbk), C" -> ["A", "B (PT B, Tbk)", "C"]: koma di dalam kurung bukan pemisah."""
    if not isinstance(teks, str):
        return []
    hasil, sekarang, dalam = [], [], 0
    for ch in teks:
        if ch == "(":
            dalam += 1
        elif ch == ")":
            dalam = max(dalam - 1, 0)
        if ch == "," and dalam == 0:
            hasil.append("".join(sekarang))
            sekarang = []
        else:
            sekarang.append(ch)
    hasil.append("".join(sekarang))
    return [h.strip() for h in hasil if h.strip()]


def pemilik_teratas(data: Data, sertakan_rencana: bool = False, teratas: int | None = 15) -> pd.DataFrame:
    """Siapa yang memiliki kabel Indonesia: jumlah kabel per pemilik (konsorsium dihitung untuk tiap anggotanya),
    dipisah domestik dan internasional, ditambah total panjang kabelnya (km)."""
    kabel = kabel_aktif(data, sertakan_rencana)
    pemilik = kabel["pemilik"] if "pemilik" in kabel else pd.Series(None, index=kabel.index)
    panjang = kabel["panjang_km"] if "panjang_km" in kabel else pd.Series(float("nan"), index=kabel.index)
    baris = [
        {"pemilik": p, "kategori": kat, "panjang_km": km}
        for teks, kat, km in zip(pemilik, kabel["kategori"], panjang) for p in dict.fromkeys(_pisah_pemilik(teks))
    ]
    kolom = ["pemilik", "kabel", "domestik", "internasional", "panjang_km"]
    if not baris:
        return pd.DataFrame(columns=kolom)
    df = pd.DataFrame(baris)
    tabel = df.groupby("pemilik").agg(
        kabel=("kategori", "size"),
        domestik=("kategori", lambda s: int((s == "domestik").sum())),
        internasional=("kategori", lambda s: int((s == "internasional").sum())),
        panjang_km=("panjang_km", lambda s: float(pd.to_numeric(s, errors="coerce").sum())),
    ).reset_index()
    tabel = tabel.sort_values(["kabel", "panjang_km", "pemilik"], ascending=[False, False, True], kind="mergesort")
    tabel = tabel.reset_index(drop=True)[kolom]
    return tabel if teratas is None else tabel.head(max(teratas, 0))


UMUR_DESAIN_TAHUN = 25


def kabel_menua(data: Data, tahun_acuan: int, umur_desain: int = UMUR_DESAIN_TAHUN, ambang_sisa: int = 5) -> pd.DataFrame:
    """Kabel aktif Indonesia yang sisa umur desainnya ``ambang_sisa`` tahun atau kurang (atau sudah lewat).

    Umur desain kabel laut umumnya ~25 tahun; setelah itu operator biasanya memensiunkan atau mengganti
    kabel. Kolom: id, nama, kategori, tahun_rfs, umur, sisa_umur (negatif = sudah lewat). Kabel tanpa
    tahun RFS dilewati. Urut dari yang paling tua.
    """
    kolom = ["id", "nama", "kategori", "tahun_rfs", "umur", "sisa_umur"]
    kabel = kabel_aktif(data)
    tahun = pd.to_numeric(kabel["tahun_rfs"], errors="coerce")
    k = kabel.assign(tahun_rfs=tahun)[tahun.notna() & (tahun <= tahun_acuan)].copy()
    if k.empty:
        return pd.DataFrame(columns=kolom)
    k["nama"] = k["id"].map(_peta_nama_kabel(k))
    k["umur"] = (tahun_acuan - k["tahun_rfs"]).astype(int)
    k["sisa_umur"] = umur_desain - k["umur"]
    k["tahun_rfs"] = k["tahun_rfs"].astype(int)
    k = k[k["sisa_umur"] <= ambang_sisa]
    return k.sort_values(["umur", "nama"], ascending=[False, True], kind="mergesort").reset_index(drop=True)[kolom]


def bandingkan_kabel(data: Data, id_a: str, id_b: str) -> pd.DataFrame:
    """Dua kabel berdampingan: kategori, status, tahun siap pakai, panjang, jumlah landing, negara, pemilik.

    Juga baris "Landing bersama": landing station yang disinggahi kedua kabel (titik kegagalan bersama).
    Id yang tidak ada ditolak dengan ValueError.
    """
    tabel = data.kabel.set_index("id")
    for i in (id_a, id_b):
        if i not in tabel.index:
            raise ValueError(f"Kabel {i!r} tidak ada di data.")
    nama_landing = data.landing.set_index("id")["kota"].to_dict()
    bersama = [nama_landing.get(x, x) for x in data.landing_dari_kabel(id_a) if x in set(data.landing_dari_kabel(id_b))]

    def isi(i: str) -> list[str]:
        k = tabel.loc[i]
        tahun = pd.to_numeric(k.get("tahun_rfs"), errors="coerce")
        panjang = pd.to_numeric(k.get("panjang_km"), errors="coerce")
        return [
            str(k.get("kategori", "-")), str(k.get("status", "-")),
            str(int(tahun)) if pd.notna(tahun) else "-",
            f"{panjang:,.0f} km".replace(",", ".") if pd.notna(panjang) else "-",
            str(len(data.landing_dari_kabel(i))),
            str(k.get("negara", "") or "-").replace("|", ", "),
            str(k.get("pemilik", "") or "-") if pd.notna(k.get("pemilik", None)) else "-",
        ]

    metrik = ["Kategori", "Status", "Siap pakai (RFS)", "Panjang", "Landing station", "Negara", "Pemilik"]
    hasil = pd.DataFrame({"metrik": metrik, "a": isi(id_a), "b": isi(id_b)})
    teks_bersama = ", ".join(bersama) if bersama else "-"
    return pd.concat([hasil, pd.DataFrame([{"metrik": "Landing bersama", "a": teks_bersama, "b": teks_bersama}])],
                     ignore_index=True)


def temuan_cepat(data: Data, tahun_acuan: int) -> list[str]:
    """Kalimat temuan singkat: jumlah kabel aktif, negara gerbang utama, landing satu kabel, kabel menua.

    Hanya memakai kabel aktif yang mendarat di Indonesia. Data tanpa kabel menghasilkan list kosong.
    """
    kabel = kabel_aktif(data)
    if kabel.empty:
        return []
    intl = int((kabel["kategori"] == "internasional").sum())
    kalimat = [f"{len(kabel)} kabel aktif mendarat di Indonesia: {intl} internasional dan {len(kabel) - intl} domestik."]
    gw = gateway_luar_negeri(data)
    if not gw.empty:
        kalimat.append(f"{gw.loc[0, 'negara']} adalah gerbang utama: {gw.loc[0, 'persen']}% kabel internasional mendarat di sana.")
    rel = data.relasi[data.relasi["id_kabel"].isin(kabel["id"])].drop_duplicates(["id_kabel", "id_landing"])
    idn = set(data.landing.loc[data.landing["negara"] == "Indonesia", "id"])
    per_landing = rel[rel["id_landing"].isin(idn)].groupby("id_landing")["id_kabel"].nunique()
    if len(per_landing):
        satu = int((per_landing == 1).sum())
        kalimat.append(f"{satu} dari {len(per_landing)} landing station Indonesia hanya dilayani satu kabel aktif.")
    tua = kabel_menua(data, tahun_acuan, ambang_sisa=0)
    if len(tua):
        kalimat.append(f"{len(tua)} kabel aktif sudah mencapai atau melewati umur desain {UMUR_DESAIN_TAHUN} tahun.")
    return kalimat
