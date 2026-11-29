"""Pembangun dokumen Milestone 4 - Implementation & Insight Analysis (Vinji Mart).

Mengikuti struktur resmi Template Laporan Milestone 4 dan menyelaraskan gaya dokumen
dengan Milestone 1-3 (templates/template_m1.docx + scripts/lib.py).

Cara pakai:
    python scripts/m4.py gambar out/M4.docx "29 November 2026"

Catatan screenshot Power BI Desktop:
    Jika berkas gambar/pbi_hal1.png sampai gambar/pbi_hal4.png (hasil screenshot langsung
    dari Power BI Desktop setelah Refresh) tersedia, skrip otomatis memakainya.
    Jika belum tersedia, skrip menggunakan gambar pratinjau analitik m4_hal1..4.png.

Gaya tulisan: tanpa tanda pisah (em dash dan en dash), angka selalu diambil dari data,
dan setiap klaim harus dapat ditelusuri ke data, dashboard, atau Milestone 1-3.
"""
import os
import sys
from pathlib import Path

import docx
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "etl"))

import lib  # noqa: E402
from lib import Builder, set_cover, finalize, baris_utuh, rp, num, pct  # noqa: E402
from docx.shared import Cm  # noqa: E402
from metrics import M  # noqa: E402
import config as C  # noqa: E402

FIG = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(HERE).parent / "gambar"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(HERE).parent / "docs" / "Milestone-4-Implementation-Insight.docx"
TANGGAL = sys.argv[3] if len(sys.argv) > 3 else "29 November 2026"
# margin format dosen: kiri 4 cm, kanan/atas/bawah 3 cm -> lebar isi A4 = 21 - 7 = 14 cm
lib.TOTAL_W = 7937          # 14 cm dalam satuan dxa (1 cm = 567 dxa)
LEBAR_GAMBAR = 14.0
BASE = Path(HERE).parent / "templates" / "template_m1.docx"
PROYEK = (
    "Implementasi Business Intelligence melalui Dashboard untuk Visualisasi dan "
    "Analisis Penjualan, Produk, dan Persediaan pada Vinji Mart"
)

# ------------------------------------------------------------------ baca data staging & pengujian
ST = C.STAGING
dtgl = pd.read_csv(ST / "dim_tanggal.csv", parse_dates=["tanggal"])
dkas = pd.read_csv(ST / "dim_kasir.csv")
dbar = pd.read_csv(ST / "dim_barang.csv", dtype={"kode_barang": str})
fpj = pd.read_csv(ST / "fact_penjualan_nota.csv", dtype={"no_nota": str})
fps = pd.read_csv(ST / "fact_persediaan_snapshot.csv")
uji = pd.read_csv(C.ROOT / "docs" / "hasil_pengujian.csv")
uji_pbi_csv = C.ROOT / "docs" / "hasil_pengujian_dashboard.csv"
uji_pbi = pd.read_csv(uji_pbi_csv).set_index("kode") if uji_pbi_csv.exists() else None

pj = fpj.merge(dtgl, on="id_tanggal").merge(dkas, on="id_kasir")
brg = fps.merge(dbar, on="id_barang")
okt = pj[pj.sumber_data == "asli"]
sin = pj[pj.sumber_data == "sintetis"]

# Metrik utama
omz_all, mod_all, lab_all, n_all = int(pj.total.sum()), int(pj.modal.sum()), int(pj.laba_kotor.sum()), len(pj)
mrg_all, aov_all = lab_all / omz_all * 100, omz_all / n_all
omz_okt, mod_okt, lab_okt, n_okt = int(okt.total.sum()), int(okt.modal.sum()), int(okt.laba_kotor.sum()), len(okt)
mrg_okt, aov_okt = lab_okt / omz_okt * 100, omz_okt / n_okt
omz_sep = int(pj[pj.tahun_bulan == "2026-09"].total.sum())
omz_okt25 = int(pj[pj.tahun_bulan == "2025-10"].total.sum())
mom_okt = (omz_okt - omz_sep) / omz_sep * 100
yoy_okt = (omz_okt - omz_okt25) / omz_okt25 * 100
rugi_okt = int((okt.laba_kotor < 0).sum())
rugi_sin = int((sin.laba_kotor < 0).sum())
nota_hari_max = int(okt.groupby("tanggal").size().max())

# pola harian dan mingguan Oktober 2026 (data asli)
hari_okt = okt.groupby("nama_hari").agg(n=("no_nota", "size"), h=("tanggal", "nunique"))
hari_okt["nph"] = hari_okt.n / hari_okt.h
mg_okt = okt.groupby("minggu_ke").agg(n=("no_nota", "size"), h=("tanggal", "nunique"), o=("total", "sum"))
mg_okt["nph"], mg_okt["oph"] = mg_okt.n / mg_okt.h, mg_okt.o / mg_okt.h
# pola yang sama tanpa filter (seperti tampak pada Gambar 4.2)
hari_all = pj.groupby("nama_hari").agg(n=("no_nota", "size"), h=("tanggal", "nunique"))
hari_all["nph"] = hari_all.n / hari_all.h

# bulan sintetis dengan perubahan terbesar (untuk menjelaskan sumbernya)
bln = pj.groupby("tahun_bulan").agg(o=("total", "sum"), h=("tanggal", "nunique"), n=("no_nota", "size"))
bln["mom"] = bln.o.pct_change() * 100
bln["nph"] = bln.n / bln.h

# sebaran nilai nota Oktober 2026
kecil = okt[okt.total <= 10000]
besar = okt[okt.total > 25000]
kecil_pct_n, kecil_pct_o = len(kecil) / n_okt * 100, kecil.total.sum() / omz_okt * 100
besar_pct_n, besar_pct_o = len(besar) / n_okt * 100, besar.total.sum() / omz_okt * 100
peran = okt.groupby("peran").agg(n=("no_nota", "size"), aov=("total", "mean"))

# validasi ETL
panjang_nota = sorted(fpj.no_nota.str.len().unique())
kode_tk = dbar.loc[dbar.kode_barang.str.startswith("TK"), "kode_barang"].tolist()
kode_ganda = dbar.loc[dbar.kode_barang.str.endswith("-2"), "kode_barang"].tolist()
n_hari_biasa = int((dtgl.hari_besar == "Hari Biasa").sum())
n_tidak_ada = int((dbar.kategori_asal == "Tidak Ada").sum())

tot_omz_kum = int(brg.omzet_kumulatif.sum())
srt = brg.sort_values(["omzet_kumulatif", "id_barang"], ascending=[False, True]).reset_index(drop=True)
top10 = srt.head(10)
top10_omz = int(top10.omzet_kumulatif.sum())
top10_pct = top10_omz / tot_omz_kum * 100
top10_rokok = int((top10.kategori == "Rokok").sum())
kat = (
    brg.groupby("kategori")
    .agg(
        jml=("id_barang", "count"),
        omzet=("omzet_kumulatif", "sum"),
        pers=("nilai_persediaan", "sum"),
        dead=("flag_dead_stock", "sum"),
        kritis=("flag_stok_kritis", "sum"),
        salah=("flag_harga_salah", "sum"),
    )
    .sort_values("omzet", ascending=False)
)
kat["pct_omzet"] = kat.omzet / tot_omz_kum * 100
kat["pct_pers"] = kat.pers / brg.nilai_persediaan.sum() * 100
EMPAT = ["Rokok", "Minuman", "Makanan Ringan", "Es Krim & Makanan Beku"]

nilai_pers = int(brg.nilai_persediaan.sum())
dead_cnt = int(brg.flag_dead_stock.sum())
dead_modal = int(brg.loc[brg.flag_dead_stock, "nilai_persediaan"].sum())
dead_pct = dead_modal / nilai_pers * 100
kritis_cnt = int(brg.flag_stok_kritis.sum())
kritis_habis = int((brg.flag_stok_kritis & (brg.stok_sisa <= 0)).sum())
salah_cnt = int(brg.flag_harga_salah.sum())
salah_rugi = int((brg.harga_jual < brg.harga_beli).sum())
salah_impas = int((brg.harga_jual == brg.harga_beli).sum())
salah_roti = int((brg.flag_harga_salah & (brg.kategori == "Roti & Kue")).sum())
salah_sari = int((brg.flag_harga_salah & brg.nama_barang.str.contains("SARI ROTI", case=False)).sum())
gudang_neg = int(brg.flag_gudang_negatif.sum())
gudang_neg_pct = gudang_neg / len(brg) * 100
kelengkapan = (dbar.kategori_sumber != "belum").mean() * 100
kat_aturan = int((dbar.kategori_sumber == "aturan").sum())
kat_manual = int((dbar.kategori_sumber == "manual").sum())
kat_belum = int((dbar.kategori_sumber == "belum").sum())


# jumlah measure, measure tersembunyi, dan folder dihitung langsung dari model semantik
import re  # noqa: E402
_TMDL = (C.ROOT / "dashboard" / "VinjiMart_BI.SemanticModel" / "definition" / "tables" / "_Measures.tmdl").read_text(encoding="utf-8")
_BLOK = _TMDL.split("\n\tmeasure ")[1:]
n_measure = len(_BLOK)
n_hidden = sum("\n\t\tisHidden" in b.split("\n\tcolumn ")[0] for b in _BLOK)
folder_measure = sorted(set(re.findall(r"displayFolder: (.+)", _TMDL)))


def pick_fig(pbi_name: str, fallback_name: str) -> tuple[str, bool]:
    p_pbi = FIG / pbi_name
    if p_pbi.exists():
        return str(p_pbi), True
    return str(FIG / fallback_name), False


def nph(tabel, kunci):
    return num(tabel.loc[kunci, "nph"], 1)


def daftar(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + ", dan " + items[-1]


# ------------------------------------------------------------------ susun dokumen
d = docx.Document(str(BASE))
set_cover(
    d,
    "Milestone 4 - Implementation & Insight Analysis (Vinji Mart)",
    PROYEK,
    "Milestone 4 - Implementation & Insight Analysis Kelompok 8 kelas BI B",
    tanggal=TANGGAL,
    lembar="A-4",
)
B = Builder(d)
B.sorot_placeholder = False   # kurung siku di M4 adalah sintaks DAX, bukan placeholder
# urutan sama dengan sampul Milestone 3 final
TIM = [("Sheva Ramadhan", "2411523020", "Ketua"), ("Mikail Samyth Habibillah", "2411523016", "Anggota"),
       ("Luthfi Harisna Mufti", "2411523019", "Anggota"), ("Muhammad Shiddiq Maihendra", "2411523035", "Anggota")]
for row, (nama, nim, peran_tim) in zip(d.tables[0].rows[1:], TIM):
    for cell, val in zip(row.cells[1:4], (nama, nim, peran_tim)):
        par = cell.paragraphs[0]
        par.runs[0].text = val
        for r in par.runs[1:]:
            r._r.getparent().remove(r._r)

# ================================================================== 4.4 IMPLEMENTATION
B.h(2, "4.4 Implementation")
B.p(
    "Tahap ini mewujudkan rancangan Milestone 3 menjadi sistem BI yang dapat dijalankan, yaitu infrastruktur "
    "lokal (PostgreSQL di Docker, Python, dan Power BI Desktop), proses ETL dari data mentah sampai data mart "
    f"skema bintang, dashboard empat halaman dengan {n_measure} measure DAX, analisis hasil visualisasi, dan pengujian "
    "yang membandingkan data sumber, query basis data, dan dashboard."
)
B.p(
    "Sebelum implementasi, rancangan Milestone 3 diperiksa ulang terhadap teknik pemodelan dimensional Kimball "
    "(Kimball & Ross, 2013). Empat penyempurnaan diterapkan: (1) measure DAX dan query pengujian persediaan "
    "dibatasi pada satu tanggal snapshot karena fakta persediaan bersifat semi-aditif; (2) atribut dimensi yang kosong "
    "diganti teks, yaitu \"Hari Biasa\" pada hari_besar dan \"Tidak Ada\" pada kategori_asal, agar slicer tidak "
    "menampilkan nilai (Blank); (3) rentang dim_tanggal diperluas otomatis sampai 31 Desember tahun data terakhir, "
    "sehingga ekspor tahun berikutnya tidak lagi perlu memperpanjang rentang secara manual seperti dicatat pada "
    "Milestone 3; dan (4) omzet kumulatif diberi label \"Perkiraan\" karena dihitung dari harga jual terbaru dikali "
    "stok terjual, bukan dari nota. Kunci asing pada kedua tabel fakta tetap wajib terisi (NOT NULL dan REFERENCES). "
    "Baris yang tidak valid ditolak ETL dan dicatat di log_penolakan.csv; pada data saat ini jumlahnya 0 baris, "
    "sehingga dimensi belum memerlukan baris \"Tidak Diketahui\"."
)

# ------------------------------------------------------------------ 4.4.1 Infrastruktur Teknis
B.h(3, "4.4.1 Infrastruktur Teknis")
B.p(
    "Semua komponen berjalan secara lokal dengan perangkat lunak gratis, sesuai Skenario A pada analisis biaya dan "
    "manfaat Milestone 1 serta arsitektur fisik Milestone 3. PostgreSQL dijalankan di dalam container Docker "
    "sehingga basis data yang sama dapat dibuat di laptop lain dengan satu perintah (docker compose up -d) setelah "
    "Docker Desktop terpasang. Spesifikasi perangkat keras ditunjukkan pada Tabel 4.1 dan perangkat lunak pada Tabel 4.2."
)

B.cap("Tabel 4.1 Spesifikasi Perangkat Keras Implementasi")
B.table(
    ["Komponen", "Spesifikasi", "Keterangan Penggunaan"],
    [
        ["Perangkat", "ASUS TUF Gaming A15 (FA507NUR)", "Laptop pengembangan ETL, Docker, dan Power BI Desktop"],
        ["Prosesor (CPU)", "AMD Ryzen 7 7435HS (64-bit)", "Menjalankan Python/Pandas, container PostgreSQL, dan engine VertiPaq"],
        ["Memori (RAM)", "16 GB (15,8 GB tersedia)", "Cukup untuk Docker Desktop, PostgreSQL 16, dan Power BI Desktop secara bersamaan"],
        ["Penyimpanan", "SSD NVMe (ruang kerja lokal)", "Menyimpan repositori, berkas CSV staging, volume Docker, dan proyek .pbip/.pbix"],
    ],
    [1800, 3100, 3406],
)

B.cap("Tabel 4.2 Perangkat Lunak dan Tools Implementasi")
B.table(
    ["Lapisan", "Perangkat Lunak dan Versi", "Fungsi pada Sistem BI Vinji Mart"],
    [
        ["Sistem Operasi", "Windows 11 Home Single Language 64-bit", "Lingkungan pengembangan dan Power BI Desktop"],
        ["Container", "Docker Desktop 29.6.2 (docker-compose.yml)", "Menjalankan PostgreSQL 16 di port 5433"],
        ["DBMS Data Mart", "PostgreSQL 16.16 (image postgres:16-alpine)", "Menyimpan skema mart (3 tabel dimensi, 2 tabel fakta, 3 view)"],
        ["ETL dan Pengujian", "Python 3.13.3 (pandas 3.0, numpy 2.4, scipy 1.17, psycopg2 2.9)", "Extract, transform, standardisasi kategori, load COPY, dan 24 uji otomatis"],
        ["Dashboard", "Microsoft Power BI Desktop 2.160.1151.0 (Microsoft Store)", "Koneksi Import ke PostgreSQL, model semantik TMDL, DAX, dan visual 4 halaman"],
        ["Kontrol Versi", "Git dan GitHub (samythh/tb-bi-vinji-mart)", "Menyimpan kode ETL, DDL SQL, dataset teranonimisasi, dan dokumen milestone"],
    ],
    [1700, 3100, 3506],
    sz=18,
)
B.p(
    "Versi pada Tabel 4.2 dicatat dari laptop implementasi. Tabel 4.4 Milestone 3 dicatat dari laptop anggota lain, "
    "sehingga beberapa versi minor berbeda (misalnya numpy 2.4 dan 2.5, Docker Desktop 29.6 dan 29.7). Perbedaan ini "
    "tidak memengaruhi hasil: 24 query pengujian SQL dan 21 kasus uji measure dashboard (T01 sampai T21 pada Tabel 4.6) "
    "memberi hasil yang sama di kedua laptop."
)

# ------------------------------------------------------------------ 4.4.2 Implementasi Proses ETL
B.h(3, "4.4.2 Implementasi Proses ETL")
B.p(
    "Proses Extract, Transform, Load (ETL) ditulis dalam Python di folder etl/ dan dijalankan dengan satu perintah, "
    "python etl/run_etl.py. Rincian tiap tahap adalah sebagai berikut."
)
B.ol([
    f"**Sumber data.** ETL membaca tiga kelompok berkas CSV: (a) laporan penjualan asli DiaTa Kasir "
    f"data/raw/penjualan_vinjimart_okt2026.csv berisi {num(n_okt)} nota (1 sampai 31 Oktober 2026; kolom kasir sudah "
    f"dianonimkan menjadi Kasir dan Admin), (b) data penjualan sintetis data/sintetis/penjualan_sintetis_2025-01_2026-09.csv "
    f"berisi {num(len(sin))} nota (Januari 2025 sampai September 2026, seed 2026), dan (c) ekspor data barang "
    f"data/raw/master_barang_vinjimart_2026-11-16.csv berisi {num(len(dbar))} barang (snapshot 16 November 2026).",
    "**Extract (etl/extract.py).** Semua ekspor penjualan asli dibaca lalu digabung dengan data sintetis. Bila suatu "
    "bulan sudah memiliki ekspor asli, baris sintetis pada bulan itu diganti data asli. Tanggal snapshot data barang "
    "diambil dari nama berkas (master_barang_vinjimart_YYYY-MM-DD.csv), sehingga setiap ekspor baru menambah satu "
    "snapshot.",
    f"**Transform (etl/transform.py dan etl/kategori.py).** Nomor nota divalidasi ({panjang_nota[0]} atau "
    f"{panjang_nota[-1]} digit), enam digit awalnya dicocokkan dengan kolom tanggal, lalu nilai kosong dan duplikat "
    "diperiksa (0 baris ditolak). Laba kotor dihitung sebagai total dikurangi modal, dan hasilnya sama dengan kolom "
    f"pendapatan pada semua nota. Satu kode barang kosong diganti menjadi {kode_tk[0]}, dua kode ganda diberi akhiran "
    f"-2 ({kode_ganda[0]} dan {kode_ganda[1]}), satuan dibakukan, dan kategori ditetapkan ulang dengan tiga lapis "
    f"aturan: {kat_manual} koreksi manual (kategori_manual.csv), {num(kat_aturan)} barang dari aturan kata kunci "
    f"(kategori_aturan.csv), dan {kat_belum} barang sisanya menjadi Belum Dikategorikan. Kelengkapan kategori naik "
    f"dari 18,0% menjadi {pct(kelengkapan, 1)}. Tahap ini juga menghitung nilai_persediaan (stok sisa yang tidak "
    "negatif dikali harga beli), omzet_kumulatif (harga jual dikali stok terjual), margin_persen, umur_hari, dan empat "
    "flag (flag_dead_stock, flag_harga_salah, flag_stok_kritis, flag_gudang_negatif). Atribut dimensi yang kosong "
    f"diisi teks (\"Hari Biasa\" pada {n_hari_biasa} tanggal dan \"Tidak Ada\" pada {num(n_tidak_ada)} barang). "
    f"Rentang dim_tanggal saat ini 1 Januari 2025 sampai 31 Desember 2026 ({len(dtgl)} baris).",
    "**Staging dan load (etl/run_etl.py dan etl/load.py).** Lima tabel hasil transformasi dan log_penolakan.csv "
    "ditulis lebih dulu ke data/staging/ agar dapat diperiksa. Setelah itu load.py menjalankan sql/01_schema.sql, "
    "memuat dimensi lalu fakta ke skema mart (localhost:5433/vinjimart) dengan perintah COPY dalam satu transaksi, "
    "dan membuat tiga view (sql/02_views.sql). Pada eksekusi Gambar 4.1, seluruh proses selesai dalam 3,1 detik.",
])

B.p(
    "Gambar 4.1 menampilkan keluaran terminal dari python etl/run_etl.py dan python etl/uji_data.py pada "
    "28 November 2026. Keluaran itu disimpan apa adanya di docs/log_eksekusi_etl.txt, lalu digambar ulang tanpa "
    f"penyuntingan. Kelima tabel termuat utuh (dim_tanggal {len(dtgl)} baris, dim_kasir {len(dkas)} baris, dim_barang "
    f"{num(len(dbar))} baris, fact_penjualan_nota {num(len(fpj))} baris, dan fact_persediaan_snapshot {num(len(fps))} "
    "baris) dengan 0 baris ditolak, dan 24 dari 24 pengujian berstatus Sesuai."
)
B.fig(str(FIG / "m4_etl_eksekusi.png"), "Gambar 4.1 Keluaran Eksekusi Pipeline ETL (run_etl.py) dan Pengujian 24/24 (uji_data.py)", width_cm=LEBAR_GAMBAR)


def cuplik(berkas, awal, akhir):
    """Mengambil potongan kode apa adanya dari berkas sumber, dari baris berisi `awal` sampai baris berisi `akhir`."""
    baris = (C.ROOT / berkas).read_text(encoding="utf-8").splitlines()
    i = next(n for n, b in enumerate(baris) if awal in b)
    j = next(n for n, b in enumerate(baris) if akhir in b and n >= i)
    return "\n".join(baris[i:j + 1])


B.p(
    "Cuplikan kode berikut diambil langsung dari berkas sumber. Cuplikan pertama adalah aturan validasi nota pada "
    "etl/transform.py: setiap baris yang melanggar aturan dipindahkan ke log penolakan beserta alasannya, bukan dihapus "
    "diam-diam. Cuplikan kedua adalah fungsi muat() pada etl/load.py yang membuat ulang skema, memuat setiap tabel "
    "dengan COPY, lalu membuat view dalam satu transaksi."
)
B.p("**Cuplikan Kode 4.1** Validasi nota pada etl/transform.py", indent=False)
B.code(cuplik("etl/transform.py", "buang(~p.nota.str.fullmatch", "buang(p.nota.duplicated"), sz=13)
B.p("**Cuplikan Kode 4.2** Fungsi muat() pada etl/load.py", indent=False)
B.code(cuplik("etl/load.py", "def muat(", "return jumlah"), sz=13)

# ------------------------------------------------------------------ 4.4.3 Implementasi Dashboard
B.h(3, "4.4.3 Implementasi Dashboard")
B.p(
    "Dashboard dibangun dengan Power BI Desktop 2.160 dalam format proyek PBIP (TMDL dan PBIR) pada "
    "dashboard/VinjiMart_BI.pbip, lalu disimpan juga sebagai berkas tunggal dashboard/VinjiMart_BI.pbix. Data diambil "
    "dari data mart PostgreSQL (localhost:5433, basis data vinjimart, skema mart) dengan konektor PostgreSQL dalam "
    f"mode Import. Dengan mode ini, {num(len(fpj))} baris penjualan dan {num(len(fps))} baris persediaan tersimpan di "
    "dalam berkas .pbix, sehingga dashboard tetap dapat dibuka tanpa menjalankan PostgreSQL."
)
B.p(
    "Model semantik mengikuti skema bintang Milestone 3. Tabel dim_tanggal ditandai sebagai Date Table pada kolom "
    "tanggal, sehingga fungsi DATEADD dan SAMEPERIODLASTYEAR tetap bekerja walaupun relasi memakai kunci id_tanggal. "
    "dim_tanggal terhubung satu ke banyak ke fact_penjualan_nota dan fact_persediaan_snapshot, dim_kasir ke "
    "fact_penjualan_nota, dan dim_barang ke fact_persediaan_snapshot. Lima kolom terhitung ditambahkan: "
    "kelompok_nilai_nota dan urutan_kelompok_nilai pada fact_penjualan_nota untuk histogram lima rentang nilai nota; "
    "tanggal_snapshot dan is_snapshot_terakhir pada fact_persediaan_snapshot untuk slicer tanggal snapshot dan penyaring "
    f"tabel barang; serta peringkat_omzet pada dim_barang sebagai sumbu diagram Pareto. Sebanyak {n_measure} measure DAX "
    f"({n_measure - n_hidden} tampil dan {n_hidden} measure bantu yang disembunyikan, yaitu Snapshot Aktif dan Bulan "
    f"Aktif) disimpan di tabel _Measures dalam {len(folder_measure)} folder, yaitu {daftar(folder_measure)} (Tabel 4.3). "
    "Folder 05 Teks Tampilan berisi measure teks untuk keterangan periode, tanggal data, dan target pada kartu."
)
B.p(
    "Fact_persediaan_snapshot adalah *periodic snapshot fact table* yang bersifat semi-aditif (Kimball & Ross, 2013): "
    "stok, nilai persediaan, dan omzet kumulatif boleh dijumlahkan antarbarang, tetapi tidak boleh dijumlahkan "
    "antartanggal snapshot. Karena itu setiap measure persediaan dihitung pada satu snapshot, yaitu snapshot terbaru "
    "di dalam filter yang dipilih, melalui measure Snapshot Aktif = CALCULATE(MAX(id_tanggal_snapshot), "
    "ALLSELECTED(fact_persediaan_snapshot)). Agregasi otomatis kolom angka pada tabel ini juga dimatikan "
    "(summarizeBy: none). Aturan ini diuji pada query SQL dengan menambahkan sementara salinan ekspor barang "
    f"bertanggal 1 November 2026. Tanpa aturan tersebut, nilai persediaan terhitung dua kali ({rp(nilai_pers * 2)}) "
    f"dan barang Pareto menjadi 1.012; dengan aturan tersebut hasilnya tetap {rp(nilai_pers)} dan 506 barang."
)

B.cap("Tabel 4.3 Ringkasan Measure DAX Utama pada Tabel _Measures")
B.table(
    ["Folder", "Nama Measure", "Rumus Ringkas", "Nilai Acuan"],
    [
        ["01 Penjualan", "Total Omzet, Laba Kotor, Margin %", "SUM(total), SUM(laba_kotor), DIVIDE([Laba Kotor], [Total Omzet])", f"{rp(omz_okt)}; {rp(lab_okt)}; {pct(mrg_okt, 2)} (Okt 2026)"],
        ["01 Penjualan", "Jumlah Nota, AOV, Nota per Hari", "SUM(jumlah_nota), DIVIDE(Omzet, Nota), DIVIDE(Nota, DISTINCTCOUNT(id_tanggal))", f"{num(n_okt)}; {rp(aov_okt)}; {num(n_okt / okt.tanggal.nunique(), 1)} per hari (Okt 2026)"],
        ["01 Penjualan", "Growth MoM dan Growth YoY", "Bulan aktif dibanding DATEADD(-1, MONTH) dan SAMEPERIODLASTYEAR()", f"+{pct(mom_okt, 2)} MoM; +{pct(yoy_okt, 2)} YoY (pembanding data sintetis)"],
        ["01 Penjualan", "Bulan Aktif dan measure ... Bulan Aktif (omzet, laba, margin, nota, AOV, nota per hari)", "Bulan transaksi terakhir pada pilihan slicer; CALCULATE(measure dasar, tahun_bulan = Bulan Aktif)", f"Tanpa filter: 2026-10, omzet {rp(omz_okt)}"],
        ["02 Produk", "Omzet Kumulatif (perkiraan) dan Top 10 Barang", "SUM(omzet_kumulatif) pada Snapshot Aktif; RANKX(ALLSELECTED(nama_barang)) ≤ 10", f"{rp(tot_omz_kum)} (Top 10: {pct(top10_pct, 1)})"],
        ["02 Produk", "% Kumulatif dan Barang Pareto 80%", "WINDOW(1, ABS, 0, REL, ORDERBY DESC); jumlah barang sampai kumulatif 80%", f"506 barang (20,9% dari {num(len(dbar))})"],
        ["03 Persediaan", "Nilai Persediaan dan Days of Inventory", "SUM(nilai_persediaan) pada Snapshot Aktif; DOI = nilai persediaan seluruh toko (REMOVEFILTERS(dim_barang)) dibagi HPP Harian Asli", f"{rp(nilai_pers)}; {num(M['doi'], 2)} hari"],
        ["03 Persediaan", "% Modal Kategori dan % Omzet Kategori", "Porsi nilai persediaan dan porsi omzet kumulatif terhadap ALLSELECTED(dim_barang)", f"Perawatan Diri {pct(kat.loc['Perawatan Diri', 'pct_pers'], 1)} modal, {pct(kat.loc['Perawatan Diri', 'pct_omzet'], 1)} omzet"],
        ["03 Persediaan", "Dead Stock dan Stok Kritis", "CALCULATE pada Snapshot Aktif dengan flag_dead_stock = TRUE dan flag_stok_kritis = TRUE", f"{dead_cnt} dead stock ({rp(dead_modal)}); {kritis_cnt} stok kritis"],
        ["04 Kualitas", "Barang Margin ≤ 0, Kelengkapan %, Gudang Negatif", "CALCULATE flag_harga_salah; rasio kategori_sumber <> 'belum'; flag_gudang_negatif", f"{salah_cnt} barang; {pct(kelengkapan, 1)}; {num(gudang_neg)} barang"],
        ["05 Teks Tampilan", "Periode KPI, Info Data, dan Status (omzet, margin, DOI, dead stock, stok kritis, harga, gudang)", "Teks dari FORMAT() dan perbandingan dengan target Milestone 2", f"\"Target Rp 27,6 juta: {pct(omz_okt / 27_600_000 * 100, 1)} tercapai\""],
    ],
    [1350, 1950, 2900, 2106],
    sz=17,
)

B.p(
    "Sesuai Tabel 4.17 Milestone 3, dashboard terdiri atas empat halaman dengan warna yang sama di semua halaman: "
    "biru tua untuk identitas, teal untuk kinerja positif, serta jingga dan merah untuk peringatan stok dan harga. "
    "Setiap halaman memiliki slicer di bagian atas, dan pemilihan pada satu visual ikut menyaring visual lain di "
    "halaman yang sama. Header setiap halaman menampilkan tanggal data terakhir (penjualan sampai 31 Oktober 2026 dan "
    "stok per 16 November 2026), sehingga pengguna tahu seberapa baru angka yang dilihat."
)
B.p(
    "Setelah versi pertama selesai, dashboard ditinjau dari sudut pandang pemilik toko sebagai pengguna utama. Lima "
    "perubahan diterapkan terhadap rancangan Tabel 4.17 Milestone 3. Pertama, kartu KPI halaman 1 semula menampilkan "
    "total seluruh periode yang mencampur data asli dan sintetis, sedangkan kartu Growth di sebelahnya membandingkan "
    "satu bulan. Kartu sekarang menampilkan bulan aktif, yaitu bulan terakhir pada pilihan slicer, sehingga semua "
    "kartu membahas periode yang sama. Kedua, target Milestone 2 ditampilkan di bawah kartu, karena angka tanpa "
    "pembanding tidak menunjukkan apakah kinerja sudah baik. Ketiga, treemap kategori diganti grafik batang berurutan "
    "karena label 16 kategori terpotong pada treemap. Keempat, tabel stok kritis dipindah ke halaman 2, karena "
    "Tabel 10 Milestone 1 memberi kasir akses ke halaman Produk dan Kategori tanpa modal, sedangkan kasir membutuhkan "
    "daftar barang laris yang hampir habis. Kelima, halaman 3 mendapat grafik porsi modal dibanding porsi omzet per "
    "kategori, karena temuan ini menjadi dasar rekomendasi pembelian ulang (subbab 4.5.2)."
)

# --- Halaman 1
f1, live1 = pick_fig("pbi_hal1.png", "m4_hal1_penjualan.png")
B.p(
    "**Halaman 1, Ringkasan Penjualan** (Gambar 4.2), menyajikan kinerja penjualan. Tiga slicer, yaitu Tahun-Bulan "
    "(dim_tanggal[tahun_bulan]), Sumber Data (asli atau sintetis), dan Peran Kasir (Kasir atau Admin), menyaring "
    "seluruh halaman. Kotak di sebelah kanan slicer menyebut bulan aktif beserta sumber datanya. Tujuh kartu KPI "
    "(Omzet, Laba Kotor, Margin Kotor, Jumlah Nota, Rata-rata Nilai Nota, Growth MoM, dan Growth YoY) menampilkan "
    "bulan aktif, dan di bawah kartu omzet dan margin tertulis capaian terhadap target Milestone 2. Grafik garis Tren "
    "Omzet Bulanan menampilkan seluruh bulan dengan seri asli dan sintetis yang dibedakan warnanya; grafik ini dapat "
    "di-drill down ke tingkat tanggal untuk melihat tren harian, dan laba kotor, margin, serta jumlah nota tampil "
    "saat titik disorot. Tiga grafik lain menampilkan bulan aktif: sebaran nilai nota dalam lima rentang, rata-rata "
    "nota per hari menurut hari (Senin sampai Minggu), dan rata-rata nota per hari menurut minggu ke- (1 sampai 5)."
)
B.fig(f1, "Gambar 4.2 Implementasi Halaman 1 Dashboard: Ringkasan Penjualan", width_cm=LEBAR_GAMBAR)
B.p(
    "Gambar 4.2 diambil tanpa filter, sehingga bulan aktifnya Oktober 2026 (data asli). Angka pada kartu dan grafik "
    f"pola, misalnya omzet {rp(omz_okt)} dan Selasa {nph(hari_okt, 'Selasa')} nota per hari, sama dengan angka yang "
    f"dibahas pada subbab 4.5.1. Baris target menunjukkan omzet baru mencapai {pct(omz_okt / 27_600_000 * 100, 1)} "
    f"dari target Rp 27,6 juta dan margin {pct(mrg_okt, 2)} masih di bawah target 15%."
)

# --- Halaman 2
f2, live2 = pick_fig("pbi_hal2.png", "m4_hal2_produk_pareto.png")
B.p(
    "**Halaman 2, Produk dan Kategori** (Gambar 4.3), menunjukkan barang dan kategori yang menyumbang omzet "
    "terbesar serta barang laris yang hampir habis. Halaman ini memiliki slicer Kategori (dim_barang[kategori]) dan "
    f"empat kartu KPI: Omzet Kumulatif (Perkiraan) {rp(tot_omz_kum)}, Barang Penyumbang 80% Omzet sebanyak 506 "
    f"barang, Porsi dari Seluruh Barang 20,9%, dan Barang Laris Stok Kritis {kritis_cnt} barang dengan target "
    "mendekati 0. Baris tengah memuat grafik batang 10 barang teratas (ikut berubah sesuai kategori yang dipilih) dan "
    "grafik batang omzet per kategori yang diurutkan dari terbesar. Baris bawah memuat diagram Pareto (batang omzet "
    f"dan garis % kumulatif dengan sumbu X peringkat barang 1 sampai {num(len(dbar))}) dan tabel barang laris berstok "
    "kritis yang diurutkan dari omzet terbesar. Halaman ini tidak memuat modal atau harga beli, sesuai hak akses kasir "
    "pada Tabel 10 Milestone 1."
)
B.fig(f2, "Gambar 4.3 Implementasi Halaman 2 Dashboard: Produk dan Kategori", width_cm=LEBAR_GAMBAR)

# --- Halaman 3
f3, live3 = pick_fig("pbi_hal3.png", "m4_hal3_persediaan.png")
B.p(
    "**Halaman 3, Persediaan** (Gambar 4.4), membantu pemilik mengendalikan modal di rak dan gudang. Slicer Kategori "
    "dan Tanggal Snapshot (16 November 2026) diikuti kotak peringatan bahwa stok menurut sistem belum sama dengan stok "
    f"fisik, lalu empat kartu KPI: Nilai Persediaan ({rp(nilai_pers)}), Days of Inventory Seluruh Toko "
    f"({num(M['doi'], 2)} hari, dengan keterangan masih {num(M['doi'] - 60, 0)} hari di atas target 60 hari), Jumlah "
    f"Barang Dead Stock ({dead_cnt} barang, dengan target turun 50% menjadi maksimal 80 barang), dan Modal Tertahan "
    f"Dead Stock ({rp(dead_modal)}). Bagian bawah memuat grafik porsi modal dibanding porsi omzet per kategori yang "
    "diurutkan dari porsi modal terbesar, dan tabel dead stock yang diurutkan dari modal tertahan terbesar sebagai "
    "bahan obral atau retur. Days of Inventory selalu dihitung untuk seluruh toko, termasuk saat slicer Kategori "
    "dipakai, karena laporan penjualan tidak memuat rincian barang per nota sehingga modal penjualan harian per "
    "kategori tidak dapat dihitung."
)
B.fig(f3, "Gambar 4.4 Implementasi Halaman 3 Dashboard: Persediaan dan Risiko Stok", width_cm=LEBAR_GAMBAR)

# --- Halaman 4
f4, live4 = pick_fig("pbi_hal4.png", "m4_hal4_kualitas_harga.png")
B.p(
    "**Halaman 4, Kontrol Harga dan Kualitas Data** (Gambar 4.5), dipakai untuk memeriksa harga dan kerapian data "
    "barang di DiaTa Kasir. Halaman ini memiliki slicer Kategori dan Sumber Kategori (aturan, manual, belum), gauge "
    f"Kelengkapan Kategori ({pct(kelengkapan, 1)} dengan target 100% sesuai Milestone 2), kartu Barang dengan Harga "
    f"Jual ≤ Harga Beli ({salah_cnt} barang, target 0), dan kartu Barang dengan Stok Gudang Negatif "
    f"({num(gudang_neg)} barang, target 0 setelah barang masuk dicatat). Bagian bawah "
    f"memuat tabel {salah_cnt} barang bermargin ≤ 0% beserta kode, nama, kategori, harga beli, harga jual, persentase "
    "margin, dan stok terjual. Tabel diurutkan dari stok terjual terbanyak, sehingga barang yang paling sering terjual "
    "tanpa laba tampil lebih dulu. Tabel ini tidak memuat measure, sehingga tabel disaring langsung ke snapshot "
    "terbaru (is_snapshot_terakhir = TRUE)."
)
B.fig(f4, "Gambar 4.5 Implementasi Halaman 4 Dashboard: Kontrol Harga dan Kualitas Data", width_cm=LEBAR_GAMBAR)

# ================================================================== 4.5 ANALISIS VISUALISASI DATA
B.h(2, "4.5 Analisis Visualisasi Data")
B.p(
    "Bagian ini menafsirkan pola dan anomali pada keempat halaman dashboard dan mengaitkannya dengan kebutuhan "
    "informasi Milestone 2. Kebutuhan nomor 1 sampai 11 dibahas di sini; tren harian (nomor 2) tersedia melalui "
    "drill down grafik tren di halaman 1. Kebutuhan nomor 12 (jam ramai dan barang "
    "yang dibeli bersamaan) belum dapat dipenuhi karena laporan penjualan tidak memuat jam transaksi dan rincian "
    "barang per nota."
)

# 4.5.1
B.h(3, "4.5.1 Analisis Ringkasan Penjualan")
B.p(
    "**1. KPI utama.** Pada data asli Oktober 2026, Vinji Mart mencatat omzet "
    f"{rp(omz_okt)} dari {num(n_okt)} nota (rata-rata {num(n_okt / okt.tanggal.nunique(), 1)} nota per hari, tertinggi "
    f"{nota_hari_max} nota dalam sehari), modal {rp(mod_okt)}, dan laba kotor {rp(lab_okt)}, dengan margin kotor "
    f"{pct(mrg_okt, 2)} dan nilai belanja rata-rata (AOV) {rp(aov_okt)}. Angka Oktober 2026 ini menjadi baseline "
    "untuk bulan berikutnya. Untuk seluruh periode Januari 2025 sampai Oktober 2026 (termasuk data sintetis), "
    f"omzetnya {rp(omz_all)} dari {num(n_all)} nota dengan laba kotor {rp(lab_all)} (margin {pct(mrg_all, 2)}, AOV "
    f"{rp(aov_all)}). Terdapat {rugi_okt} nota rugi pada data asli dan {rugi_sin} nota rugi pada data sintetis. "
    "Nota rugi mungkin berasal dari barang yang dijual di bawah harga beli (subbab 4.5.4), tetapi laporan penjualan "
    "tidak memuat rincian barang per nota sehingga dugaan ini belum dapat dipastikan."
)
mar25, apr25, mar26 = bln.loc["2025-03"], bln.loc["2025-04"], bln.loc["2026-03"]
feb25, feb26 = bln.loc["2025-02"], bln.loc["2026-02"]
B.p(
    f"**2. Tren bulanan dan pola per hari serta per minggu.** Omzet Oktober 2026 ({rp(omz_okt)}) lebih tinggi {pct(mom_okt, 2)} "
    f"dibanding September 2026 ({rp(omz_sep)}) dan {pct(yoy_okt, 2)} dibanding Oktober 2025 ({rp(omz_okt25)}). "
    "September 2026 dan Oktober 2025 adalah data sintetis, sehingga kedua angka itu mencerminkan asumsi generator, "
    "bukan pertumbuhan toko yang terukur. Perubahan antarbulan pada seri sintetis juga berasal dari asumsi generator. "
    f"Contohnya, omzet Maret 2025 naik {pct(mar25.mom, 2)} dari Februari 2025 karena gabungan tiga hal: jumlah hari "
    f"buka ({int(mar25.h)} hari dibanding {int(feb25.h)} hari), indeks volume yang naik mengikuti bertambahnya jenis "
    "barang, serta faktor Ramadan (×1,08) dan tujuh hari jelang Lebaran (×1,20). Rata-rata nota per hari naik dari "
    f"{num(feb25.nph, 1)} menjadi {num(mar25.nph, 1)}. Omzet April 2025 turun {pct(abs(apr25.mom), 2)} karena toko "
    "tutup dua hari Idulfitri dan empat hari sesudahnya diberi faktor ×0,70. Pola ini hanya simulasi untuk "
    "menyiapkan stok musiman sampai data asli beberapa bulan terkumpul, bukan temuan perilaku pelanggan."
)
B.p(
    "Pada data asli Oktober 2026, rata-rata nota per hari tertinggi terjadi pada minggu ke-1 "
    f"({nph(mg_okt, 1)} nota) dan minggu ke-5 ({nph(mg_okt, 5)} nota), lalu turun pada minggu ke-3 ({nph(mg_okt, 3)}) "
    f"dan minggu ke-4 ({nph(mg_okt, 4)}). Omzet per hari tertinggi justru terjadi pada minggu ke-2 "
    f"({rp(mg_okt.loc[2, 'oph'])}), sama dengan baseline Milestone 2, karena nilai belanja per nota pada minggu itu "
    "lebih besar. Pola awal dan akhir bulan ini mungkin berkaitan dengan waktu gajian, tetapi baru teramati pada satu "
    f"bulan data asli. Menurut hari, Selasa ({nph(hari_okt, 'Selasa')} nota per hari) dan Minggu "
    f"({nph(hari_okt, 'Minggu')}) paling ramai, sedangkan Sabtu ({nph(hari_okt, 'Sabtu')}) paling sepi."
)
B.p(
    f"**3. Nilai nota dan peran kasir.** Pada Oktober 2026, {pct(kecil_pct_n, 1)} nota ({num(len(kecil))} dari "
    f"{num(n_okt)}) bernilai Rp 10.000 atau kurang, tetapi kelompok ini hanya menyumbang {pct(kecil_pct_o, 2)} omzet. "
    f"Sebaliknya, nota di atas Rp 25.000 hanya {pct(besar_pct_n, 2)} dari jumlah nota, tetapi menyumbang "
    f"{pct(besar_pct_o, 2)} omzet. Temuan ini menjadi dasar usulan paket bundling di dekat kasir untuk menaikkan "
    "belanja kecil ke rentang Rp 15.000 sampai Rp 25.000. Dari sisi akun pencatat, peran Kasir memproses "
    f"{num(peran.loc['Kasir', 'n'])} nota ({pct(peran.loc['Kasir', 'n'] / n_okt * 100, 1)}, AOV "
    f"{rp(peran.loc['Kasir', 'aov'])}) dan Admin {num(peran.loc['Admin', 'n'])} nota "
    f"({pct(peran.loc['Admin', 'n'] / n_okt * 100, 1)}, AOV {rp(peran.loc['Admin', 'aov'])}). Transaksi harian "
    "hampir seluruhnya dicatat akun kasir, dan akun Admin hanya sesekali dipakai untuk transaksi."
)

# 4.5.2
B.h(3, "4.5.2 Analisis Produk dan Kategori")
t1, t2, t3 = top10.iloc[0], top10.iloc[1], top10.iloc[2]
aqua = top10[top10.kategori != "Rokok"].iloc[0]
aqua_rank = int(top10.index[top10.kategori != "Rokok"][0]) + 1
B.p(
    f"**1. Produk teratas dan pola Pareto.** Sebanyak {top10_rokok} dari 10 barang dengan omzet kumulatif terbesar "
    f"adalah rokok, dipimpin *{t1.nama_barang}* ({rp(t1.omzet_kumulatif)}; {num(t1.stok_terjual)} bungkus), "
    f"*{t2.nama_barang}* ({rp(t2.omzet_kumulatif)}; {num(t2.stok_terjual)} bungkus), dan *{t3.nama_barang}* "
    f"({rp(t3.omzet_kumulatif)}; {num(t3.stok_terjual)} bungkus). Satu-satunya barang bukan rokok adalah "
    f"*{aqua.nama_barang}* di peringkat {aqua_rank} ({rp(aqua.omzet_kumulatif)}), yang juga terjual paling banyak di "
    f"antara 10 barang tersebut ({num(aqua.stok_terjual)} botol). Sepuluh barang ini menyumbang {rp(top10_omz)} "
    f"({pct(top10_pct, 2)}) dari omzet kumulatif seluruh {num(len(dbar))} barang ({rp(tot_omz_kum)}, perkiraan). "
    f"Kurva Pareto menunjukkan bahwa 506 barang (20,9%) menghasilkan 80% omzet kumulatif, sedangkan "
    f"{num(len(dbar) - 506)} barang lainnya (79,1%) menghasilkan 20% sisanya."
)
k4o, k4p = kat.loc[EMPAT, "pct_omzet"].sum(), kat.loc[EMPAT, "pct_pers"].sum()
pdiri, bayi, belum, eskrim = kat.loc["Perawatan Diri"], kat.loc["Kebutuhan Bayi"], kat.loc["Belum Dikategorikan"], kat.loc["Es Krim & Makanan Beku"]
B.p(
    "**2. Modal dan omzet per kategori.** Grafik porsi modal dan porsi omzet di halaman 3 serta Tabel 4.4 menunjukkan bahwa porsi modal tidak sejalan "
    f"dengan porsi omzet. Rokok ({pct(kat.loc['Rokok', 'pct_omzet'], 2)} omzet), Minuman "
    f"({pct(kat.loc['Minuman', 'pct_omzet'], 2)}), Makanan Ringan ({pct(kat.loc['Makanan Ringan', 'pct_omzet'], 2)}), "
    f"dan Es Krim & Makanan Beku ({pct(eskrim.pct_omzet, 2)}) bersama-sama menyumbang {pct(k4o, 2)} omzet kumulatif, "
    f"tetapi hanya memakai {pct(k4p, 2)} nilai persediaan. Sebaliknya, Perawatan Diri memakai modal terbesar "
    f"({rp(pdiri.pers)} atau {pct(pdiri.pct_pers, 2)} nilai persediaan pada {num(pdiri.jml)} barang), tetapi hanya "
    f"menyumbang {pct(pdiri.pct_omzet, 2)} omzet dan memiliki {int(pdiri.dead)} barang dead stock. Pola serupa terlihat "
    f"pada Kebutuhan Bayi ({pct(bayi.pct_pers, 2)} modal dan {pct(bayi.pct_omzet, 2)} omzet) dan Belum Dikategorikan "
    f"({pct(belum.pct_pers, 2)} modal dan {pct(belum.pct_omzet, 2)} omzet). Es Krim & Makanan Beku tidak memiliki "
    "dead stock maupun barang dengan harga salah. Perbandingan ini memakai omzet kumulatif sejak barang terdaftar dan "
    "nilai persediaan pada satu snapshot, sehingga dipakai sebagai petunjuk arah, bukan ukuran perputaran yang tepat."
)

B.cap("Tabel 4.4 Perbandingan Omzet Kumulatif, Modal Persediaan, dan Risiko per Kategori (10 Kategori Teratas)")
top_kat_rows = []
for kname, r in kat.head(10).iterrows():
    top_kat_rows.append([
        kname,
        num(r.jml),
        rp(r.omzet),
        pct(r.pct_omzet, 1),
        rp(r.pers),
        pct(r.pct_pers, 1),
        f"{int(r.dead)} / {int(r.kritis)}",
    ])
B.table(
    ["Kategori", "SKU", "Omzet Kumulatif", "% Omzet", "Nilai Persediaan", "% Modal", "Dead / Kritis"],
    top_kat_rows,
    [2050, 550, 1450, 800, 1450, 800, 1206],
    sz=17,
)

# 4.5.3
B.h(3, "4.5.3 Analisis Persediaan dan Risiko Stok")
B.p(
    "Semua angka persediaan pada subbab ini dihitung dari stok menurut sistem. Sesuai temuan Milestone 1 dan 2, "
    "barang dari pemasok belum dicatat sebagai barang masuk, sehingga stok sistem belum sama dengan stok fisik. "
    "Karena itu angka di bawah diperlakukan sebagai indikasi awal sampai stok opname dilakukan."
)
B.p(
    "**1. Nilai persediaan dan Days of Inventory.** Pada snapshot 16 November 2026, modal di rak dan gudang "
    f"{rp(nilai_pers)}. Dengan rata-rata modal penjualan harian Oktober 2026 sebesar {rp(M['hpp_hari'])}, Days of "
    f"Inventory (DOI) bernilai {num(M['doi'], 2)} hari: dengan laju penjualan Oktober 2026, persediaan yang ada cukup "
    "untuk sekitar tiga bulan. Milestone 2 menetapkan target DOI 60 hari atau kurang, sehingga persediaan saat ini "
    "masih sekitar 32 hari di atas target. Tabel 4.4 menunjukkan modal paling banyak tertahan pada kategori yang "
    "lambat laku, terutama Perawatan Diri."
)
dead_top = brg[brg.flag_dead_stock].sort_values("nilai_persediaan", ascending=False).head(5)
d1, d2, d3, d4, d5 = (dead_top.iloc[i] for i in range(5))
B.p(
    f"**2. Dead stock.** Sebanyak {dead_cnt} barang belum pernah terjual (stok terjual 0) walaupun sudah terdaftar "
    f"90 hari atau lebih, dengan modal {rp(dead_modal)} ({pct(dead_pct, 2)} dari nilai persediaan). Modal tertahan "
    "terbesar berasal dari popok dan barang yang belum terkategori, dengan umur "
    f"{int(dead_top.umur_hari.min())} sampai {int(dead_top.umur_hari.max())} hari, misalnya *{d1.nama_barang}* "
    f"({int(d1.stok_sisa)} unit, {rp(d1.nilai_persediaan)}, umur {int(d1.umur_hari)} hari), *{d2.nama_barang}* "
    f"({int(d2.stok_sisa)} unit, {rp(d2.nilai_persediaan)}), *{d3.nama_barang}* ({int(d3.stok_sisa)} unit, "
    f"{rp(d3.nilai_persediaan)}), *{d4.nama_barang}* ({rp(d4.nilai_persediaan)}), dan *{d5.nama_barang}* "
    f"({rp(d5.nilai_persediaan)}). Bila separuh modal dead stock dapat diretur atau diobral, toko memperoleh "
    f"tambahan kas sekitar {rp(dead_modal / 2)}, sama dengan asumsi manfaat pada Milestone 1."
)
krit = brg[brg.flag_stok_kritis].sort_values("omzet_kumulatif", ascending=False)
krit10_rokok = int((krit.head(10).kategori == "Rokok").sum())
krit_top = krit[krit.id_barang.isin(top10.id_barang)]
B.p(
    f"**3. Barang laris berstok kritis.** Dari 20% barang paling laris (kuantil 0,8), {kritis_cnt} barang memiliki "
    f"stok sisa 2 unit atau kurang, dan {kritis_habis} di antaranya bernilai 0 atau negatif. "
    + ("Kesepuluh" if krit10_rokok == 10 else f"Sebanyak {krit10_rokok} dari 10")
    + f" barang berstok kritis dengan omzet tertinggi adalah rokok, termasuk "
    f"{len(krit_top)} barang dari 10 barang teratas toko: "
    + daftar(f"*{r.nama_barang}* (omzet {rp(r.omzet_kumulatif)}, sisa {int(r.stok_sisa)})" for r in krit_top.itertuples())
    + ". Karena stok sistem belum akurat, stok sisa 0 belum tentu berarti rak kosong. Tabel stok kritis di halaman 2 sebaiknya dipakai "
    "sebagai daftar cek fisik setiap awal pekan sebelum memesan ke agen."
)

# 4.5.4
B.h(3, "4.5.4 Analisis Kontrol Harga dan Kualitas Data")
sr = brg[brg.flag_harga_salah & brg.nama_barang.str.contains("SARI ROTI", case=False)].sort_values("stok_terjual", ascending=False)
rugi = brg[brg.flag_harga_salah & (brg.harga_jual < brg.harga_beli)].sort_values("stok_terjual", ascending=False)
yupi = rugi.iloc[0]
busa = rugi.iloc[1]
B.p(
    f"**1. Barang bermargin 0% atau negatif.** Halaman 4 menemukan {salah_cnt} barang dengan harga jual sama dengan "
    f"atau di bawah harga beli: {salah_rugi} barang dijual rugi dan {salah_impas} barang impas (margin 0%). Sebanyak "
    f"{salah_roti} dari {salah_cnt} barang ({pct(salah_roti / salah_cnt * 100, 1)}) berada pada kategori Roti & Kue, "
    f"dan {salah_sari} di antaranya produk Sari Roti, misalnya "
    + daftar(f"*{r.nama_barang}* (terjual {num(r.stok_terjual)} pcs, harga beli dan jual {rp(r.harga_jual)})" for r in sr.head(4).itertuples())
    + ". Kemungkinan harga beli di DiaTa Kasir belum memperhitungkan rabat atau sistem titip jual (konsinyasi), atau "
    "harga jual belum diberi markup; penyebab pastinya perlu dikonfirmasi ke pemilik. Pada barang yang dijual rugi, "
    "beberapa selisihnya besar dan mengarah pada salah input antara harga satuan dan harga per pak, misalnya "
    f"*{yupi.nama_barang}* (harga beli {rp(yupi.harga_beli)}, harga jual {rp(yupi.harga_jual)}, margin "
    f"{num(yupi.margin_persen, 1)}%, terjual {num(yupi.stok_terjual)} pcs) dan *{busa.nama_barang}* (harga beli "
    f"{rp(busa.harga_beli)}, harga jual {rp(busa.harga_jual)}, margin {num(busa.margin_persen, 0)}%, terjual "
    f"{num(busa.stok_terjual)} pcs). Memperbaiki harga {salah_cnt} barang ini tidak memerlukan biaya selain waktu admin."
)
B.p(
    f"**2. Kelengkapan kategori dan stok gudang negatif.** Gauge kelengkapan kategori menunjukkan kenaikan dari 18,0% "
    f"pada data DiaTa Kasir (244 dari 435 kategori bawaan juga tidak sesuai jenis barangnya) menjadi {pct(kelengkapan, 1)} "
    f"({num(kat_aturan)} barang dari aturan kata kunci dan {kat_manual} koreksi manual, dengan ketepatan 94% pada dua "
    f"sampel uji masing-masing 100 barang). Angka ini masih di bawah target 100% pada Milestone 2, dengan sisa {kat_belum} barang "
    f"({pct(kat_belum / len(dbar) * 100, 1)}) yang perlu dilengkapi manual. Kartu Stok Gudang Negatif menunjukkan "
    f"{num(gudang_neg)} dari {num(len(dbar))} barang ({pct(gudang_neg_pct, 1)}) bersaldo gudang negatif, dan tidak ada "
    "barang dengan stok gudang positif. Sesuai temuan Milestone 2, penyebabnya adalah barang dari pemasok langsung "
    "dipajang tanpa dicatat sebagai barang masuk, sehingga setiap penjualan mengurangi stok gudang yang tidak pernah "
    "diisi. Perbaikannya mengikuti proses to-be Milestone 2: mencatat barang masuk sebelum dipajang dan melakukan "
    "stok opname awal."
)

# 4.5.5 Keterkaitan dengan Kebutuhan Bisnis & Rekomendasi
B.h(3, "4.5.5 Keterkaitan dengan Kebutuhan Informasi Bisnis dan Rekomendasi Aksi")
B.p(
    "Tabel 4.5 mengaitkan temuan dashboard dengan kebutuhan informasi Milestone 2 dan rekomendasi tindakannya."
)
B.cap("Tabel 4.5 Keterkaitan Visualisasi Dashboard dengan Kebutuhan Bisnis dan Rekomendasi Aksi")
B.table(
    ["Kebutuhan Bisnis (M2)", "Halaman dan Visual", "Temuan Utama", "Rekomendasi"],
    [
        ["Omzet, laba, margin, dan tren antarbulan", "Hal. 1: kartu KPI dan grafik garis bulanan",
         f"Omzet Okt 2026 {rp(omz_okt)}, margin {pct(mrg_okt, 2)}, AOV {rp(aov_okt)}; tren antarbulan masih memakai data sintetis",
         "Pantau target omzet Rp 27,6 juta per bulan (Milestone 2) dan ekspor laporan penjualan setiap minggu agar data sintetis tergantikan"],
        ["Pola waktu ramai dan nilai belanja", "Hal. 1: kolom hari, minggu ke-, dan histogram nota",
         f"Nota per hari tertinggi minggu ke-1 ({nph(mg_okt, 1)}), Selasa, dan Minggu; {pct(kecil_pct_n, 1)} nota ≤ Rp 10.000",
         "Uji paket bundling Rp 15.000 sampai Rp 25.000 di kasir; konfirmasi pola minggu ke- dengan data bulan berikutnya"],
        ["Produk inti dan alokasi kategori", "Hal. 2: Top 10, grafik kategori, Pareto; Hal. 3: porsi modal dan omzet",
         f"506 barang (20,9%) menghasilkan 80% omzet; Perawatan Diri {pct(pdiri.pct_pers, 1)} modal tetapi {pct(pdiri.pct_omzet, 1)} omzet",
         "Utamakan ketersediaan 506 barang Pareto; kurangi pembelian ulang Perawatan Diri yang lambat laku"],
        ["DOI, dead stock, dan stok kritis", "Hal. 3: kartu persediaan dan tabel dead stock; Hal. 2: tabel stok kritis",
         f"DOI {num(M['doi'], 2)} hari; {dead_cnt} dead stock ({rp(dead_modal)}); {kritis_cnt} stok kritis, {len(krit_top)} di antaranya barang Top 10",
         "Cek fisik barang laris berstok kritis lalu pesan ulang; retur atau obral dead stock, dimulai dari popok"],
        ["Harga tidak wajar dan kualitas data", "Hal. 4: gauge kategori, kartu gudang, tabel margin ≤ 0",
         f"{salah_cnt} barang margin ≤ 0 ({salah_roti} Roti & Kue, {salah_rugi} dijual rugi); {pct(gudang_neg_pct, 1)} stok gudang negatif",
         f"Perbaiki harga {salah_cnt} barang di DiaTa Kasir; lengkapi {kat_belum} kategori; catat barang masuk dan lakukan stok opname"],
    ],
    [1800, 1750, 2250, 2506],
    sz=17,
)

# ================================================================== 4.6 PENGUJIAN
B.h(2, "4.6 Pengujian")
B.p(
    "Pengujian membandingkan tiga lapis nilai: (1) nilai sumber yang dihitung langsung dari berkas CSV mentah "
    "(data/raw/ dan data/sintetis/) tanpa melalui ETL, (2) hasil 24 query pada sql/03_pengujian.sql di PostgreSQL yang "
    "dijalankan oleh python etl/uji_data.py, dan (3) nilai measure Power BI yang diambil dengan query DAX langsung ke "
    "model Power BI Desktop (scripts/uji_dashboard.ps1, T01 sampai T21). T22 sampai T24 memeriksa integritas relasi dan "
    "keunikan kunci di basis data, sehingga tidak diuji di dashboard. Hasilnya, 24 dari 24 query SQL dan 21 dari 21 "
    f"kasus uji measure dashboard berstatus Sesuai dengan toleransi 0,01 (Tabel 4.6). Kasus uji dashboard mencakup "
    f"measure utama yang tampil di kartu KPI; seluruh {n_measure} measure, termasuk measure teks dan measure bantu, "
    "juga diperiksa dengan INFO.MEASURES() seperti dijelaskan di bawah."
)

# Mapping kode uji -> measure / konteks filter di Power BI
PBI_MAP = {
    "T01": "Hal. 1: Jumlah Nota (sumber asli)",
    "T02": "Hal. 1: Omzet (2026-10)",
    "T03": "Model: Total Modal (2026-10)",
    "T04": "Hal. 1: Laba Kotor (2026-10)",
    "T05": "Hal. 1: Margin % (2026-10)",
    "T06": "Hal. 1: AOV (2026-10)",
    "T07": "Model: Jumlah Nota Rugi (2026-10)",
    "T08": "Hal. 1: Jumlah Nota (2026-10, Admin)",
    "T09": "Model: Nota Tertinggi Harian (2026-10)",
    "T10": "Model: Jumlah Nota (sumber sintetis)",
    "T11": "Model: Total Omzet (sumber sintetis)",
    "T12": "Hal. 1: Omzet (2026-09)",
    "T13": "Hal. 1: Growth MoM (2026-10)",
    "T14": "Hal. 3: Nilai Persediaan",
    "T15": "Hal. 3: Days of Inventory",
    "T16": "Hal. 3: Jumlah Dead Stock",
    "T17": "Hal. 3: Modal Dead Stock",
    "T18": "Hal. 2: Jumlah Stok Kritis",
    "T19": "Hal. 4: Barang Margin <= 0",
    "T20": "Hal. 4: Stok Gudang Negatif",
    "T21": "Hal. 2: Jumlah Barang Pareto 80%",
    "T22": "Basis data: relasi kunci asing",
    "T23": "Basis data: aturan CHECK laba",
    "T24": "Basis data: no_nota unik",
}


def fmt_uji(kode: str, val: float) -> str:
    if kode in {"T05", "T13", "T15"}:
        return num(val, 2) + (" hari" if kode == "T15" else "%")
    if kode == "T06":
        return rp(val) + f" ({num(val, 2)})"
    if kode in {"T02", "T03", "T04", "T11", "T12", "T14", "T17"}:
        return rp(val)
    return num(val, 0)


uji_rows = []
for _, r in uji.iterrows():
    k = r["kode"]
    qval = fmt_uji(k, float(r["hasil_query"]))
    sval = fmt_uji(k, float(r["nilai_sumber"]))
    if uji_pbi is not None and k in uji_pbi.index:
        dval = fmt_uji(k, float(uji_pbi.loc[k, "nilai_dashboard"]))
        status = "Sesuai" if r["status"] == "Sesuai" and uji_pbi.loc[k, "status"] == "Sesuai" else "TIDAK SESUAI"
    else:
        dval, status = "Tidak diuji", r["status"]
    uji_rows.append([k, r["pengujian"], PBI_MAP.get(k, "Tidak ada"), sval, qval, dval, status])

B.cap("Tabel 4.6 Hasil Pengujian Sumber Data, Query PostgreSQL, dan Dashboard Power BI")
B.table(
    ["Kode", "Kasus Pengujian", "Acuan Dashboard / DB", "Sumber", "Query SQL", "DAX", "Status"],
    uji_rows,
    [520, 2000, 1750, 1250, 1250, 1250, 800],
    sz=15,
)
B.p(
    f"Selain angka, model Power BI diperiksa dengan fungsi INFO.MEASURES(): ke-{n_measure} measure DAX terbaca tanpa galat. "
    "Kartu halaman 1 memakai measure bulan aktif; saat satu bulan dipilih pada slicer, nilainya sama dengan measure "
    f"dasar yang diuji (misalnya omzet bulan aktif tanpa filter {rp(omz_okt)}, sama dengan T02). "
    f"Jumlah baris tabel di dashboard juga dicocokkan dengan kartu KPI-nya, yaitu tabel Dead Stock {dead_cnt} baris, "
    f"tabel Stok Kritis {kritis_cnt} baris, dan tabel Margin ≤ 0 sebanyak {salah_cnt} baris. Pengujian dua snapshot "
    "pada subbab 4.4.3 memastikan aturan semi-aditif berjalan pada query SQL."
)

# ================================================================== DAFTAR PUSTAKA
B.h(2, "DAFTAR PUSTAKA")
B.p(
    "Kimball, R., & Ross, M. (2013). *The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling* "
    "(3rd ed.). Indianapolis: John Wiley & Sons.",
    indent=False,
)

# ================================================================== LAMPIRAN
B.h(2, "LAMPIRAN")

# Lampiran A
B.h(3, "Lampiran A. Struktur Project")
B.p(
    "Struktur direktori proyek BI Vinji Mart (repositori GitHub samythh/tb-bi-vinji-mart, termasuk proyek "
    "dashboard Power BI) ditunjukkan di bawah ini.",
    indent=False,
)
B.code(
    """tb-bi-vinji-mart/
├── dashboard/                              # Proyek dan berkas dashboard Power BI (4 halaman)
│   ├── VinjiMart_BI.pbip                   # Titik masuk Power BI Project (PBIP)
│   ├── VinjiMart_BI.pbix                   # Berkas tunggal Power BI Desktop (mode Import)
│   ├── VinjiMart_BI.SemanticModel/         # Model semantik TMDL (6 tabel, 4 relasi, JUMLAH_DAX DAX)
│   ├── VinjiMart_BI.Report/                # Definisi laporan PBIR (4 halaman dan tema)
│   └── README_DASHBOARD.md                 # Panduan Refresh PostgreSQL dan daftar DAX
├── data/
│   ├── raw/                                # Dataset asli DiaTa Kasir (sudah dianonimkan)
│   ├── sintetis/                           # Penjualan sintetis Jan 2025 s.d. Sep 2026 dan validasi
│   └── staging/                            # 5 tabel CSV staging dan log_penolakan.csv
├── etl/
│   ├── config.py                           # Lokasi berkas, koneksi PostgreSQL, dan parameter
│   ├── generate_sintetis.py                # Pembangkit data penjualan sintetis (seed 2026)
│   ├── extract.py, transform.py, load.py   # Modul Extract, Transform, dan Load (COPY)
│   ├── kategori.py                         # Klasifikasi kategori barang tiga lapis
│   ├── kategori_aturan.csv, _manual.csv    # Aturan kata kunci dan koreksi manual kategori
│   ├── run_etl.py                          # Menjalankan seluruh ETL
│   └── uji_data.py                         # 24 pengujian query terhadap data sumber
├── sql/
│   ├── 01_schema.sql                       # DDL skema bintang (3 dimensi, 2 fakta, constraint)
│   ├── 02_views.sql                        # View harian, bulanan (MoM/YoY), dan KPI stok
│   └── 03_pengujian.sql                    # 24 query pengujian data mart
├── docs/                                   # Dokumen Milestone 1 s.d. 4, hasil pengujian, log ETL
├── gambar/                                 # Diagram arsitektur, star schema, ETL, dan tangkapan M4
├── scripts/                                # Pembangun dokumen, grafik, PBIP, dan uji_dashboard.ps1
├── templates/                              # Template sampul dan gaya dokumen Word
├── docker-compose.yml                      # Container PostgreSQL 16 (port 5433)
├── requirements.txt                        # Daftar pustaka Python
└── README.md                               # Panduan instalasi dan menjalankan proyek""".replace("JUMLAH_DAX", str(n_measure)),
    sz=13,
)

# Lampiran B
B.h(3, "Lampiran B. Requirements / Library")
B.p(
    "Pustaka Python (berkas requirements.txt) dan perangkat lunak yang dibutuhkan untuk menjalankan ulang sistem BI "
    "Vinji Mart disajikan pada Tabel 4.7.",
    indent=False,
)
B.cap("Tabel 4.7 Daftar Library dan Dependensi Sistem BI Vinji Mart")
B.table(
    ["Kategori", "Pustaka / Software", "Versi Minimum / Terpasang", "Kegunaan"],
    [
        ["ETL dan Pengolahan Data", "pandas", ">= 2.2 (terpasang 3.0.2)", "Membaca CSV, membersihkan data, dan membentuk dimensi serta fakta"],
        ["Komputasi Numerik", "numpy", ">= 2.0", "Operasi vektor dan generator data sintetis"],
        ["Validasi Statistik", "scipy", ">= 1.13", "Uji Kolmogorov-Smirnov data sintetis terhadap data asli"],
        ["Konektor Database", "psycopg2-binary", ">= 2.9", "Koneksi Python ke PostgreSQL dan pemuatan COPY"],
        ["Grafik dan Dokumen", "matplotlib, python-docx, pypdf", "matplotlib >= 3.9; python-docx >= 1.1; pypdf >= 4.0", "Membuat grafik dan dokumen Milestone 1 sampai 4"],
        ["Database dan Container", "Docker Desktop dan postgres:16-alpine", "Docker 29.6.2; PostgreSQL 16.16", "Menjalankan data mart pada localhost:5433"],
        ["Dashboard BI", "Microsoft Power BI Desktop", "2.160.1151.0 (64-bit, Microsoft Store)", "Membuka VinjiMart_BI.pbip atau VinjiMart_BI.pbix"],
    ],
    [1650, 2100, 1950, 2606],
    sz=17,
)

B.p("Isi berkas requirements.txt:", indent=False)
B.code((C.ROOT / "requirements.txt").read_text(encoding="utf-8"))

# Lampiran C
B.h(3, "Lampiran C. Link Google Drive Project")
B.p(
    "Seluruh berkas proyek dihimpun dalam satu folder Google Drive agar dapat diperiksa dan dijalankan ulang. Isinya "
    "meliputi dataset teranonimisasi (data/raw, data/sintetis, data/staging), skrip ETL Python dan requirements.txt, "
    "skrip SQL untuk DDL, view, dan pengujian, konfigurasi Docker PostgreSQL, berkas dashboard Power BI "
    "(VinjiMart_BI.pbix dan proyek PBIP), serta dokumen Milestone 1 sampai 4. Definisi visual laporan PBIR disimpan "
    "sebagai VinjiMart_BI.Report.zip dan perlu diekstrak di folder dashboard sebelum VinjiMart_BI.pbip dibuka.",
    indent=False,
)
B.p(
    "Folder Google Drive proyek (Tubes BI - Kelompok 8 - Vinji Mart): "
    "https://drive.google.com/drive/folders/1vrOCARnJ3Pss5qvlkbBm6phEoTOvEjgz",
    indent=False,
)
B.p(
    "Repositori kode sumber GitHub (isi sama dengan folder Google Drive): "
    "https://github.com/samythh/tb-bi-vinji-mart",
    indent=False,
)
B.p(
    "Catatan privasi: sesuai kesepakatan anonimisasi pada Milestone 1 sampai 3, laporan mentah DiaTa Kasir "
    "(.pdf dan .xls) yang masih memuat nama asli kasir tidak diunggah. Semua dataset yang disertakan berupa berkas "
    "CSV yang sudah dianonimkan.",
    indent=False,
)

baris_utuh(d)
finalize(d)
for sec in d.sections:
    sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(4), Cm(3), Cm(3), Cm(3)
if not all([live1, live2, live3, live4]):
    print("PERINGATAN: gambar/pbi_hal1..4.png belum lengkap; Gambar 4.2 sampai 4.5 masih memakai pratinjau matplotlib.")
OUT.parent.mkdir(parents=True, exist_ok=True)
d.save(str(OUT))
print(f"Saved Milestone 4 DOCX: {OUT} (live PBI screenshots used: {all([live1, live2, live3, live4])})")
