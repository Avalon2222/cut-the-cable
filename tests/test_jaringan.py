"""Uji graf jaringan dan simulasi kabel putus dengan data mainan yang kecil dan mudah dibayangkan."""

import json

import networkx as nx
import pandas as pd
import pytest

from src import jaringan
from src.muat_data import Data


def buat_data_mainan() -> Data:
    """
    Jaringan mainan:
      SG (Singapura) --[int-1]-- BTM (Batam) --[dom-1]-- JKT (Jakarta) --[dom-2]-- SBY (Surabaya)
      SG (Singapura) --[int-2]-- JKT (Jakarta)
      JKT --[dom-3]-- ANC (Ancol, 5 km dari Jakarta)   <- sengaja berdekatan untuk uji sisi darat
      MND (Manado) --[int-3, rencana]-- GUM (Guam)
      PDG (Padang) --[dom-4]-- MTW (Mentawai)           <- pulau kecil yang tidak tersambung ke mana pun
    """
    landing = pd.DataFrame(
        [
            ("sg", "Singapore, Singapore", "Singapore", "Singapore", 1.30, 103.80, ""),
            ("gum", "Alupang, Guam", "Alupang", "Guam", 13.5, 144.8, ""),
            ("btm", "Batam, Indonesia", "Batam", "Indonesia", 1.10, 104.0, "Sumatra & Kepulauan Riau"),
            ("jkt", "Jakarta, Indonesia", "Jakarta", "Indonesia", -6.20, 106.80, "Jawa"),
            ("anc", "Ancol, Indonesia", "Ancol", "Indonesia", -6.12, 106.83, "Jawa"),
            ("sby", "Surabaya, Indonesia", "Surabaya", "Indonesia", -7.25, 112.75, "Jawa"),
            ("mnd", "Manado, Indonesia", "Manado", "Indonesia", 1.50, 124.85, "Sulawesi"),
            ("pdg", "Padang, Indonesia", "Padang", "Indonesia", -0.95, 100.35, "Sumatra & Kepulauan Riau"),
            ("mtw", "Tua Pejat, Indonesia", "Tua Pejat", "Indonesia", -2.05, 99.60, "Sumatra & Kepulauan Riau"),
        ],
        columns=["id", "nama", "kota", "negara", "lat", "lon", "wilayah"],
    )
    kabel = pd.DataFrame(
        [
            ("int-1", "Batam-Singapore", "internasional", "aktif", 2010, "Indonesia|Singapore"),
            ("int-2", "Jakarta-Singapore", "internasional", "aktif", 2015, "Indonesia|Singapore"),
            ("int-3", "Manado-Guam", "internasional", "rencana", 2028, "Guam|Indonesia"),
            ("dom-1", "Batam-Jakarta", "domestik", "aktif", 2012, "Indonesia"),
            ("dom-2", "Jakarta-Surabaya", "domestik", "aktif", 2013, "Indonesia"),
            ("dom-3", "Jakarta-Ancol", "domestik", "aktif", 2014, "Indonesia"),
            ("dom-4", "Padang-Mentawai", "domestik", "aktif", 2016, "Indonesia"),
            ("tr-1", "Transit", "transit", "aktif", 2000, "Malaysia|Thailand"),
        ],
        columns=["id", "nama", "kategori", "status", "tahun_rfs", "negara"],
    )
    relasi = pd.DataFrame(
        [
            ("int-1", "btm", 0), ("int-1", "sg", 1),
            ("int-2", "jkt", 0), ("int-2", "sg", 1),
            ("int-3", "mnd", 0), ("int-3", "gum", 1),
            ("dom-1", "btm", 0), ("dom-1", "jkt", 1),
            ("dom-2", "jkt", 0), ("dom-2", "sby", 1),
            ("dom-3", "jkt", 0), ("dom-3", "anc", 1),
            ("dom-4", "pdg", 0), ("dom-4", "mtw", 1),
        ],
        columns=["id_kabel", "id_landing", "urutan"],
    )
    return Data(kabel=kabel, landing=landing, relasi=relasi, geo={"type": "FeatureCollection", "features": []}, meta={})


@pytest.fixture
def data():
    return buat_data_mainan()


def test_graf_mengabaikan_transit_dan_rencana(data):
    G = jaringan.bangun_graf(data, radius_darat_km=0)
    assert G.has_edge("btm", "sg") and G.has_edge("jkt", "sby")
    assert not G.has_edge("mnd", "gum"), "kabel rencana tidak boleh masuk kecuali diminta"
    G2 = jaringan.bangun_graf(data, sertakan_rencana=True, radius_darat_km=0)
    assert G2.has_edge("mnd", "gum")


def test_sisi_darat_hanya_untuk_tetangga_dekat_senegara(data):
    pasangan = set(map(frozenset, jaringan.pasangan_darat(data.landing, 60)))
    assert frozenset({"jkt", "anc"}) in pasangan          # 9 km
    assert frozenset({"jkt", "sby"}) not in pasangan      # 660 km
    assert frozenset({"btm", "sg"}) not in pasangan       # 30 km tetapi beda negara
    assert jaringan.pasangan_darat(data.landing, 0) == []


def test_tanpa_pemutusan_semua_aman(data):
    hasil = jaringan.simulasi(data, set(), radius_darat_km=0)
    assert set(hasil["nama"].str.contains("Indonesia"))
    assert (hasil["status"] == "Aman").all()
    # Padang & Mentawai punya kabel tetapi tidak pernah tersambung ke luar negeri
    assert not hasil.set_index("id").loc["pdg", "internasional_awal"]
    assert hasil.set_index("id").loc["jkt", "pintu_awal"] == 2


def test_putus_kabel_batam_singapura(data):
    hasil = jaringan.simulasi(data, {"int-1"}, radius_darat_km=0).set_index("id")
    # Batam masih punya dom-1 ke Jakarta, dan Jakarta punya int-2 -> masih tersambung ke dunia, tapi tinggal 1 kabel
    assert hasil.loc["btm", "status"] == "Rentan (1 kabel tersisa)"
    assert hasil.loc["btm", "internasional_sisa"]
    assert hasil.loc["btm", "pintu_sisa"] == 1
    assert hasil.loc["jkt", "status"] == "Aman"


def test_putus_semua_kabel_ke_singapura(data):
    hasil = jaringan.simulasi(data, {"int-1", "int-2"}, radius_darat_km=0).set_index("id")
    assert hasil.loc["btm", "status"] == "Terputus dari dunia"
    assert hasil.loc["jkt", "status"] == "Terputus dari dunia"
    assert hasil.loc["sby", "status"] == "Terputus dari dunia"   # tidak kehilangan kabel, tetapi komponennya terisolasi
    assert hasil.loc["sby", "n_kabel_sisa"] == 1
    assert hasil.loc["pdg", "status"] == "Aman"                  # memang tidak pernah tersambung


def test_gelap_total(data):
    hasil = jaringan.simulasi(data, {"dom-2"}, radius_darat_km=0).set_index("id")
    assert hasil.loc["sby", "status"] == "Gelap total"
    assert hasil.loc["sby", "kabel_hilang"] == "Jakarta-Surabaya"
    assert hasil.loc["jkt", "status"] == "Kehilangan jalur"      # dari 3 kabel tinggal 2, masih internasional


def test_sisi_darat_menyelamatkan_ancol(data):
    # Tanpa sisi darat, Ancol gelap total bila dom-3 putus; dengan sisi darat 60 km ia tetap "online" lewat Jakarta.
    tanpa = jaringan.simulasi(data, {"dom-3"}, radius_darat_km=0).set_index("id")
    dengan = jaringan.simulasi(data, {"dom-3"}, radius_darat_km=60).set_index("id")
    assert tanpa.loc["anc", "status"] == "Gelap total"
    assert dengan.loc["anc", "status"] == "Hidup lewat darat"    # kabelnya habis, tetapi Jakarta 9 km jauhnya
    assert dengan.loc["anc", "internasional_sisa"]
    assert dengan.loc["anc", "pintu_sisa"] == 2


def test_ringkasan_wilayah_dan_angka(data):
    hasil = jaringan.simulasi(data, {"int-1", "int-2"}, radius_darat_km=0)
    tabel = jaringan.ringkas_wilayah(hasil)
    assert tabel.loc["Jawa", "Terputus dari dunia"] == 3
    assert tabel.loc["Jawa", "% terdampak"] == 100
    angka = jaringan.ringkas_angka(hasil)
    assert angka["terputus"] == 4 and angka["pintu_awal"] == 2 and angka["pintu_sisa"] == 0


def test_gateway_luar_negeri(data):
    g = jaringan.gateway_luar_negeri(data).set_index("negara")
    assert g.loc["Singapore", "n_kabel"] == 2 and g.loc["Singapore", "persen"] == 100
    assert "Guam" not in g.index                                  # rencana tidak dihitung
    g2 = jaringan.gateway_luar_negeri(data, sertakan_rencana=True).set_index("negara")
    assert g2.loc["Guam", "n_kabel"] == 1


def test_tentukan_status_aturan_dasar():
    assert jaringan.tentukan_status(0, 0, False, False) == "Aman"
    assert jaringan.tentukan_status(2, 0, True, False) == "Gelap total"
    assert jaringan.tentukan_status(2, 0, True, True) == "Hidup lewat darat"
    assert jaringan.tentukan_status(1, 0, False, False) == "Gelap total"
    assert jaringan.tentukan_status(2, 1, True, False) == "Terputus dari dunia"
    assert jaringan.tentukan_status(2, 1, True, True) == "Rentan (1 kabel tersisa)"
    assert jaringan.tentukan_status(3, 2, True, True) == "Kehilangan jalur"
    assert jaringan.tentukan_status(3, 3, True, True) == "Aman"


def test_jarak_haversine_jakarta_singapura():
    assert jaringan.jarak_km(-6.2, 106.8, 1.3, 103.8) == pytest.approx(895, abs=15)
    assert jaringan.jarak_km(0, 0, 0, 0) == 0


def test_data_sungguhan_konsisten():
    """Data asli di data/: setiap relasi menunjuk kabel dan landing station yang ada, geometri lengkap."""
    from src import muat_data

    d = muat_data.muat_semua()
    assert set(d.relasi["id_kabel"]) <= set(d.kabel["id"])
    assert set(d.relasi["id_landing"]) <= set(d.landing["id"])
    assert set(d.kabel["kategori"]) == {"domestik", "internasional", "transit"}
    id_geo = {f["properties"]["id"] for f in d.geo["features"]}
    assert set(d.kabel["id"]) <= id_geo
    idn = d.landing[d.landing["negara"] == "Indonesia"]
    assert idn["wilayah"].ne("").all()
    hasil = jaringan.simulasi(d, set())
    assert (hasil["status"] == "Aman").all()
    assert json.dumps(d.meta)  # META.json terbaca


def test_kabel_per_tahun_data_asli():
    from src.muat_data import muat_semua
    d = muat_semua()
    t = jaringan.kabel_per_tahun(d)
    k = d.kabel[d.kabel["kategori"].isin(["domestik", "internasional"])]
    assert t["jumlah"].sum() == k["tahun_rfs"].notna().sum()   # kabel transit tidak ikut
    assert t["tahun_rfs"].is_monotonic_increasing
    assert t["tahun_rfs"].dtype.kind == "i"
    assert set(t["kategori"]) <= {"domestik", "internasional"}


def test_kabel_aktif_tanpa_rencana_dan_transit(data):
    ids = set(jaringan.kabel_aktif(data)["id"])
    assert ids == {"int-1", "int-2", "dom-1", "dom-2", "dom-3", "dom-4"}


def test_kabel_aktif_bisa_menyertakan_rencana(data):
    ids = set(jaringan.kabel_aktif(data, sertakan_rencana=True)["id"])
    assert "int-3" in ids       # kabel rencana ikut kalau diminta
    assert "tr-1" not in ids    # kabel transit tetap tidak pernah masuk


def test_data_center_punya_koordinat_valid():
    from src.muat_data import muat_data_center

    dc = muat_data_center()
    assert len(dc) > 0
    assert dc[["lat", "lon"]].notna().all().all()
    # Semua lokasi harus jatuh di sekitar kepulauan Indonesia.
    assert dc["lat"].between(-11, 6).all()
    assert dc["lon"].between(95, 141).all()


def test_komponen_internasional_dan_pintu_keluar():
    data = buat_data_mainan()
    G = jaringan.bangun_graf(data)
    asing = jaringan._komponen_internasional(G)
    assert asing["sby"] and asing["btm"]          # tersambung ke Singapura lewat Jakarta/Batam
    assert not asing["mtw"] and not asing["pdg"]  # pulau kecil yang terpisah
    assert not asing["mnd"]                       # kabel ke Guam masih rencana

    pintu = jaringan._pintu_keluar(G, {"int-1", "int-2", "int-3"})
    assert pintu["sby"] == 2 and pintu["sg"] == 2
    assert pintu["pdg"] == 0 and pintu["mnd"] == 0


def test_pintu_keluar_berkurang_saat_kabel_putus():
    data = buat_data_mainan()
    G = jaringan.bangun_graf(data, putus=["int-2"])
    assert jaringan._pintu_keluar(G, {"int-1", "int-2"})["jkt"] == 1


def test_ringkas_angka_tanpa_pemutusan_semua_aman(data):
    hasil = jaringan.simulasi(data, set(), radius_darat_km=0)
    angka = jaringan.ringkas_angka(hasil)
    assert angka["aman"] == angka["n_landing"] > 0
    assert angka["gelap"] == angka["terputus"] == angka["rentan"] == 0
    assert angka["pintu_sisa"] == angka["pintu_awal"]


def test_ringkas_angka_hasil_kosong():
    kosong = pd.DataFrame(columns=["n_kabel_awal", "status", "pintu_awal", "pintu_sisa"])
    angka = jaringan.ringkas_angka(kosong)
    assert angka["n_landing"] == 0 and angka["pintu_awal"] == 0 and angka["pintu_sisa"] == 0


def test_ringkas_wilayah_persen_terdampak(data):
    hasil = jaringan.simulasi(data, {"int-1", "int-2"}, radius_darat_km=0)
    tabel = jaringan.ringkas_wilayah(hasil)
    assert (tabel["Total"] == tabel[list(jaringan.STATUS)].sum(axis=1)).all()
    assert (tabel["Terdampak"] == tabel["Total"] - tabel["Aman"]).all()
    assert tabel["% terdampak"].between(0, 100).all()
    # Wilayah paling parah ada di urutan teratas.
    assert tabel["Terputus / gelap"].is_monotonic_decreasing


def test_graf_tanpa_sisi_ke_diri_sendiri_untuk_landing_dobel():
    d = buat_data_mainan()
    d.relasi = pd.concat([d.relasi, pd.DataFrame([("dom-2", "jkt", 2)], columns=["id_kabel", "id_landing", "urutan"])],
                         ignore_index=True)
    G = jaringan.bangun_graf(d)
    assert not any(a == b for a, b in G.edges())
    assert G["jkt"]["sby"]["kabel"] == {"dom-2"}


def test_relasi_ke_landing_tak_dikenal_dilewati():
    d = buat_data_mainan()
    d.relasi = pd.concat([d.relasi, pd.DataFrame([("dom-2", "hantu", 2)], columns=["id_kabel", "id_landing", "urutan"])],
                         ignore_index=True)
    G = jaringan.bangun_graf(d)
    assert "hantu" not in G
    hasil = jaringan.simulasi(d, {"int-1"})
    assert len(hasil) == (d.landing["negara"] == "Indonesia").sum()


def test_simulasi_tanpa_landing_indonesia_hasil_kosong_utuh():
    d = buat_data_mainan()
    d.landing = d.landing[d.landing["negara"] != "Indonesia"].reset_index(drop=True)
    hasil = jaringan.simulasi(d, {"int-1"})
    assert hasil.empty
    assert {"status", "n_kabel_awal", "wilayah"} <= set(hasil.columns)
    assert jaringan.ringkas_angka(hasil)["n_landing"] == 0


def test_ringkas_wilayah_label_wilayah_kosong(data):
    data.landing.loc[data.landing["id"] == "pdg", "wilayah"] = ""
    data.landing.loc[data.landing["id"] == "mtw", "wilayah"] = None
    tabel = jaringan.ringkas_wilayah(jaringan.simulasi(data, set()))
    assert "" not in tabel.index
    assert tabel.loc["Tidak diketahui", "Total"] == 2


def test_simulasi_kabel_tanpa_nama_tidak_error():
    d = buat_data_mainan()
    d.kabel.loc[d.kabel["id"] == "int-1", "nama"] = None
    hasil = jaringan.simulasi(d, {"int-1", "dom-1"})
    btm = hasil.set_index("id").loc["btm"]
    assert btm["kabel_hilang"] == "Batam-Jakarta; int-1"


def test_gateway_kabel_tanpa_nama_pakai_id():
    d = buat_data_mainan()
    d.kabel.loc[d.kabel["id"] == "int-1", "nama"] = None
    tabel = jaringan.gateway_luar_negeri(d).set_index("negara")
    assert tabel.loc["Singapore", "kabel"] == "Jakarta-Singapore; int-1"


def test_pasangan_darat_landing_dobel_tanpa_sisi_ke_diri_sendiri():
    d = buat_data_mainan()
    dobel = pd.concat([d.landing, d.landing[d.landing["id"] == "jkt"]], ignore_index=True)
    pasangan = jaringan.pasangan_darat(dobel, 60)
    assert all(a != b for a, b in pasangan)
    d.landing = dobel
    G = jaringan.bangun_graf(d)
    assert nx.number_of_selfloops(G) == 0


def test_gateway_luar_negeri_jumlah_seri_urut_abjad():
    kabel = pd.DataFrame({"id": [f"k{i:02d}" for i in range(60)], "nama": [f"K{i:02d}" for i in range(60)],
                          "kategori": "internasional", "status": "aktif"})
    landing = pd.DataFrame({"id": ["idn"] + [f"L{i:02d}" for i in range(60)], "nama": "x", "kota": "x",
                            "negara": ["Indonesia"] + [f"N{i:02d}" for i in range(60)],
                            "lat": 0.0, "lon": 0.0, "wilayah": ""})
    relasi = [{"id_kabel": f"k{i:02d}", "id_landing": "idn", "urutan": 0} for i in range(60)]
    for i in range(60):
        for k in range(i % 3 + 1):
            relasi.append({"id_kabel": f"k{(i + k) % 60:02d}", "id_landing": f"L{i:02d}", "urutan": 1})
    data = Data(kabel=kabel, landing=landing, relasi=pd.DataFrame(relasi), geo={"features": []}, meta={})
    tabel = jaringan.gateway_luar_negeri(data)
    tiga = tabel[tabel["n_kabel"] == 3]["negara"].tolist()
    assert tiga == sorted(tiga)
    assert list(tabel.index) == list(range(len(tabel)))


def test_putus_satu_id_sebagai_string(data):
    satu = jaringan.simulasi(data, "int-1").set_index("id")
    daftar = jaringan.simulasi(data, ["int-1"]).set_index("id")
    assert satu.loc["btm", "n_kabel_sisa"] == daftar.loc["btm", "n_kabel_sisa"] == 1
    assert not jaringan.bangun_graf(data, "int-1").has_edge("btm", "sg")


def test_landing_tanpa_negara_bukan_jalur_luar_negeri():
    d = buat_data_mainan()
    # Mentawai kehilangan data negaranya: Padang tetap tidak punya jalur ke luar negeri.
    d.landing.loc[d.landing["id"] == "mtw", "negara"] = None
    hasil = jaringan.simulasi(d, []).set_index("id")
    assert not hasil.loc["pdg", "internasional_awal"]


def test_gateway_abaikan_negara_kosong():
    d = buat_data_mainan()
    d.landing.loc[d.landing["id"] == "sg", "negara"] = "  "
    d.landing.loc[d.landing["id"] == "gum", "negara"] = None
    tabel = jaringan.gateway_luar_negeri(d, sertakan_rencana=True)
    assert tabel.empty
    assert list(tabel.columns) == ["negara", "n_kabel", "kabel", "persen"]


def test_putus_id_berspasi_dan_kosong(data):
    biasa = jaringan.simulasi(data, ["int-1"]).set_index("id")
    berspasi = jaringan.simulasi(data, [" int-1 ", "", None]).set_index("id")
    assert berspasi.loc["btm", "n_kabel_sisa"] == biasa.loc["btm", "n_kabel_sisa"] == 1
    assert not jaringan.bangun_graf(data, " int-1").has_edge("btm", "sg")


def test_kabel_kritis_mengurutkan_dampak_satu_kabel():
    tabel = jaringan.kabel_kritis(buat_data_mainan(), teratas=None)
    # rencana (int-3) tidak ikut; 6 kabel aktif
    assert set(tabel["id"]) == {"int-1", "int-2", "dom-1", "dom-2", "dom-3", "dom-4"}
    assert tabel.iloc[0]["id"] == "dom-4"          # Padang & Mentawai gelap total
    assert tabel.iloc[0]["gelap_total"] == 2
    per = tabel.set_index("id")
    assert per.loc["dom-2", "gelap_total"] == 1    # Surabaya
    assert per.loc["dom-3", "terputus"] == 1       # Ancol hidup lewat darat
    assert per.loc["int-2", "terputus"] == 0
    assert len(jaringan.kabel_kritis(buat_data_mainan(), teratas=2)) == 2
    assert jaringan.kabel_kritis(buat_data_mainan(), teratas=-1).empty


def test_pemilik_teratas_konsorsium_dan_koma_dalam_kurung():
    data = buat_data_mainan()
    pemilik = {"int-1": "Telkom, Super (PT Super, Tbk)", "int-2": "Telkom", "dom-1": "Super (PT Super, Tbk)",
               "dom-2": "Telkom, Telkom", "dom-3": None, "dom-4": "Moratel"}
    data.kabel["pemilik"] = data.kabel["id"].map(pemilik)
    data.kabel["panjang_km"] = 100.0
    tabel = jaringan.pemilik_teratas(data, teratas=None)
    assert list(tabel["pemilik"]) == ["Telkom", "Super (PT Super, Tbk)", "Moratel"]
    telkom = tabel.iloc[0]
    assert (telkom["kabel"], telkom["domestik"], telkom["internasional"]) == (3, 1, 2)
    assert telkom["panjang_km"] == 300.0


def test_pemilik_teratas_tanpa_kolom_pemilik():
    assert jaringan.pemilik_teratas(buat_data_mainan()).empty


def test_kabel_menua_hanya_kabel_aktif_mendekati_umur_desain(data):
    # Acuan 2036: int-1 (2010) umur 26 -> lewat 1 tahun; int-2 (2015) umur 21 -> sisa 4; dom-4 (2016) sisa 5.
    hasil = jaringan.kabel_menua(data, 2036, umur_desain=25, ambang_sisa=4)
    assert list(hasil["id"]) == ["int-1", "dom-1", "dom-2", "dom-3", "int-2"]
    assert hasil.loc[0, "sisa_umur"] == -1 and hasil.loc[0, "umur"] == 26
    # Kabel transit dan rencana tidak pernah ikut.
    assert not {"tr-1", "int-3"} & set(hasil["id"])


def test_kabel_menua_tidak_ada_yang_tua(data):
    assert jaringan.kabel_menua(data, 2020).empty


def test_bandingkan_kabel_dan_landing_bersama(data):
    hasil = jaringan.bandingkan_kabel(data, "int-2", "dom-2").set_index("metrik")
    assert hasil.loc["Kategori", "a"] == "internasional" and hasil.loc["Kategori", "b"] == "domestik"
    assert hasil.loc["Siap pakai (RFS)", "b"] == "2013"
    assert hasil.loc["Landing station", "a"] == "2"
    assert hasil.loc["Negara", "a"] == "Indonesia, Singapore"
    # Keduanya singgah di Jakarta.
    assert hasil.loc["Landing bersama", "a"] == "Jakarta"
    tanpa = jaringan.bandingkan_kabel(data, "int-1", "dom-4").set_index("metrik")
    assert tanpa.loc["Landing bersama", "a"] == "-"


def test_bandingkan_kabel_id_tidak_ada(data):
    with pytest.raises(ValueError, match="tidak ada"):
        jaringan.bandingkan_kabel(data, "int-1", "zzz")


def test_temuan_cepat_jaringan_mainan(data):
    kalimat = jaringan.temuan_cepat(data, 2036)
    assert kalimat[0] == "6 kabel aktif mendarat di Indonesia: 2 internasional dan 4 domestik."
    assert kalimat[1] == "Singapore adalah gerbang utama: 100% kabel internasional mendarat di sana."
    # btm (2 kabel), jkt (4), anc/sby/pdg/mtw (1 masing-masing); Manado hanya punya kabel rencana.
    assert kalimat[2] == "4 dari 6 landing station Indonesia hanya dilayani satu kabel aktif."
    # 2036: int-1 (2010) sudah 26 tahun.
    assert kalimat[3] == "1 kabel aktif sudah mencapai atau melewati umur desain 25 tahun."
    assert len(jaringan.temuan_cepat(data, 2020)) == 3
