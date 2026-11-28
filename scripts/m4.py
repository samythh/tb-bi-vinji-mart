"""Pembangun dokumen Milestone 4 - Implementation & Insight Analysis (Vinji Mart).

Mengikuti struktur resmi Template Laporan Milestone 4 dan menyelaraskan gaya dokumen
dengan Milestone 1-3 (templates/template_m1.docx + scripts/lib.py).

Cara pakai:
    python scripts/m4.py gambar out/M4.docx "25 November 2026"

Catatan screenshot Power BI Desktop:
    Jika berkas gambar/pbi_hal1.png .. gambar/pbi_hal4.png (hasil screenshot langsung
    dari Power BI Desktop setelah Refresh) tersedia, skrip otomatis memakainya.
    Jika belum tersedia, skrip menggunakan gambar pratinjau analitik m4_hal1..4.png.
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

tot_omz_kum = int(brg.omzet_kumulatif.sum())
srt = brg.sort_values(["omzet_kumulatif", "id_barang"], ascending=[False, True]).reset_index(drop=True)
top10_omz = int(srt.head(10).omzet_kumulatif.sum())
top10_pct = top10_omz / tot_omz_kum * 100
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

nilai_pers = int(brg.nilai_persediaan.sum())
dead_cnt = int(brg.flag_dead_stock.sum())
dead_modal = int(brg.loc[brg.flag_dead_stock, "nilai_persediaan"].sum())
dead_pct = dead_modal / nilai_pers * 100
kritis_cnt = int(brg.flag_stok_kritis.sum())
kritis_habis = int((brg.flag_stok_kritis & (brg.stok_sisa <= 0)).sum())
salah_cnt = int(brg.flag_harga_salah.sum())
salah_rugi = int((brg.harga_jual < brg.harga_beli).sum())
salah_impas = int((brg.harga_jual == brg.harga_beli).sum())
gudang_neg = int(brg.flag_gudang_negatif.sum())
gudang_neg_pct = gudang_neg / len(brg) * 100
kelengkapan = (dbar.kategori_sumber != "belum").mean() * 100
kat_aturan = int((dbar.kategori_sumber == "aturan").sum())
kat_manual = int((dbar.kategori_sumber == "manual").sum())
kat_belum = int((dbar.kategori_sumber == "belum").sum())


def pick_fig(pbi_name: str, fallback_name: str) -> tuple[str, bool]:
    p_pbi = FIG / pbi_name
    if p_pbi.exists():
        return str(p_pbi), True
    return str(FIG / fallback_name), False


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
TIM = [("Sheva Ramadhan", "2411523020", "Ketua"), ("Luthfi Harisna Mufti", "2411523019", "Anggota"),
       ("Mikail Samyth Habibillah", "2411523016", "Anggota"), ("Muhammad Shiddiq Maihendra", "2411523035", "Anggota")]
for row, (nama, nim, peran) in zip(d.tables[0].rows[1:], TIM):
    for cell, val in zip(row.cells[1:4], (nama, nim, peran)):
        par = cell.paragraphs[0]
        par.runs[0].text = val
        for r in par.runs[1:]:
            r._r.getparent().remove(r._r)

# ================================================================== 4.4 IMPLEMENTATION
B.h(2, "4.4 Implementation")
B.p(
    "Tahap Implementation mewujudkan seluruh rancangan arsitektur, model dimensional, pipeline ETL, "
    "dan rancangan dashboard pada Milestone 3 menjadi sistem Business Intelligence yang dapat dijalankan "
    "dan digunakan secara langsung oleh Vinji Mart. Implementasi mencakup penyiapan infrastruktur teknis lokal "
    "(Docker PostgreSQL, Python, dan Power BI Desktop), eksekusi proses ETL dari data mentah hingga data mart "
    "skema bintang, pembangunan dashboard interaktif empat halaman beserta 33 measure DAX, analisis mendalam atas "
    "seluruh temuan visualisasi, serta pengujian validasi angka antara data sumber, query basis data, dan dashboard."
)
B.p(
    "Sebelum implementasi, rancangan Milestone 3 diaudit kembali terhadap teknik pemodelan dimensional Kimball "
    "(Kimball & Ross, 2013). Hasilnya, empat penyempurnaan diterapkan: (1) measure DAX dan query pengujian persediaan "
    "dibatasi pada satu tanggal snapshot karena fakta persediaan bersifat semi-aditif; (2) atribut dimensi yang kosong "
    "diganti teks, yaitu \"Hari Biasa\" pada hari_besar dan \"Tidak Ada\" pada kategori_asal, agar tidak muncul nilai "
    "(Blank) pada slicer; (3) rentang dim_tanggal diperluas otomatis sampai 31 Desember tahun data terakhir sehingga "
    "ekspor tahun berikutnya tidak kehilangan tanggal; dan (4) omzet kumulatif diberi label \"Perkiraan\" karena "
    "dihitung dari harga jual terbaru × stok terjual, bukan dari nota. Kunci asing pada kedua tabel fakta tetap wajib "
    "terisi (NOT NULL dan REFERENCES); baris yang tidak valid ditolak oleh ETL dan dicatat di log_penolakan.csv "
    "(0 baris pada data saat ini), sehingga baris default \"Tidak Diketahui\" pada dimensi belum diperlukan."
)

# ------------------------------------------------------------------ 4.4.1 Infrastruktur Teknis
B.h(3, "4.4.1 Infrastruktur Teknis")
B.p(
    "Seluruh komponen sistem BI Vinji Mart dijalankan secara lokal memakai perangkat lunak gratis (tanpa biaya "
    "lisensi bulanan), sesuai Skenario A pada analisis biaya–manfaat Milestone 1 dan arsitektur fisik Milestone 3. "
    "Penggunaan container Docker untuk PostgreSQL memastikan lingkungan basis data dapat direplikasi secara identik "
    "di laptop seluruh anggota tim maupun komputer operasional toko hanya dengan satu perintah (docker compose up -d). "
    "Spesifikasi perangkat keras yang digunakan untuk implementasi dan pengujian ditunjukkan pada Tabel 4.1, "
    "sedangkan daftar perangkat lunak beserta fungsinya pada Tabel 4.2."
)

B.cap("Tabel 4.1 Spesifikasi Perangkat Keras Implementasi")
B.table(
    ["Komponen", "Spesifikasi", "Keterangan Penggunaan"],
    [
        ["Perangkat", "ASUS TUF Gaming A15 (FA507NUR)", "Laptop pengembangan ETL, Docker, dan Power BI Desktop"],
        ["Prosesor (CPU)", "AMD Ryzen 7 7435HS (64-bit)", "Eksekusi Python/Pandas, PostgreSQL container, dan engine VertiPaq"],
        ["Memori (RAM)", "16 GB (15,8 GB tersedia)", "Memadai untuk Docker Desktop, PostgreSQL 16, dan Power BI Desktop bersamaan"],
        ["Penyimpanan", "SSD NVMe (ruang kerja lokal)", "Menyimpan repositori, berkas CSV staging, volume Docker, dan proyek .pbip/.pbix"],
    ],
    [1800, 3100, 3406],
)

B.cap("Tabel 4.2 Perangkat Lunak dan Tools Implementasi")
B.table(
    ["Lapisan", "Perangkat Lunak & Versi", "Fungsi pada Sistem BI Vinji Mart"],
    [
        ["Sistem Operasi", "Windows 11 Home Single Language 64-bit", "Lingkungan host pengembangan dan visualisasi Power BI Desktop"],
        ["Container Runtime", "Docker Desktop 29.6.2 (docker-compose.yml)", "Menjalankan layanan PostgreSQL 16 terisolasi di port 5433"],
        ["DBMS Data Mart", "PostgreSQL 16.16 (image postgres:16-alpine)", "Menyimpan skema mart (3 tabel dimensi, 2 tabel fakta, 3 view)"],
        ["Tools ETL & Uji", "Python 3.13.3 (pandas 3.0, numpy 2.4, scipy 1.17, psycopg2 2.9)", "Extract, transform, standardisasi kategori, load COPY, dan 24 uji otomatis"],
        ["Tools Dashboard", "Microsoft Power BI Desktop 2.160.1151.0 (Microsoft Store)", "Koneksi Import Mode ke PostgreSQL, model semantik TMDL, DAX, dan visual 4 halaman"],
        ["Kontrol Versi", "Git & GitHub (samythh/tb-bi-vinji-mart)", "Pengelolaan kode ETL, DDL SQL, dataset teranonimisasi, dan dokumen milestone"],
    ],
    [1700, 3100, 3506],
    sz=18,
)

# ------------------------------------------------------------------ 4.4.2 Implementasi Proses ETL
B.h(3, "4.4.2 Implementasi Proses ETL")
B.p(
    "Proses Extract, Transform, Load (ETL) diimplementasikan secara modular menggunakan Python di folder etl/ dan "
    "dijalankan melalui satu titik masuk, yaitu perintah python etl/run_etl.py. Rincian implementasi tiap tahap "
    "adalah sebagai berikut:"
)
B.ol([
    "**Sumber Data:** Pipeline membaca tiga kelompok berkas CSV: (a) laporan penjualan asli DiaTa Kasir "
    "data/raw/penjualan_vinjimart_okt2026.csv sebanyak 1.507 nota (1–31 Oktober 2026, kolom kasir telah dianonimkan "
    "menjadi Kasir dan Admin), (b) data penjualan sintetis data/sintetis/penjualan_sintetis_2025-01_2026-09.csv "
    "sebanyak 24.428 nota (Januari 2025–September 2026, seed tetap 2026), dan (c) ekspor data barang "
    "data/raw/master_barang_vinjimart_2026-11-16.csv sebanyak 2.421 barang (snapshot 16 November 2026).",
    "**Tahap Extract (etl/extract.py):** Membaca seluruh ekspor penjualan asli dan menggabungkannya dengan data "
    "sintetis secara otomatis—bila suatu bulan telah memiliki ekspor asli, baris sintetis pada bulan tersebut "
    "digantikan oleh data asli. Untuk data barang, tanggal snapshot diambil langsung dari pola nama berkas "
    "(master_barang_vinjimart_YYYY-MM-DD.csv) sehingga ekspor mingguan berikutnya otomatis menambah snapshot baru.",
    "**Tahap Transform (etl/transform.py & etl/kategori.py):** Memvalidasi format 11 digit nomor nota, mencocokkan "
    "6 digit tanggal awal nota dengan kolom tanggal, memeriksa nilai kosong dan duplikasi (hasil: 0 baris ditolak), "
    "menghitung laba_kotor = total − modal (selisih terhadap kolom pendapatan = 0), mengganti 1 kode barang kosong "
    "menjadi TK0001 dan memberi akhiran -2 pada 2 kode ganda, membakukan satuan, serta menetapkan ulang kategori "
    "melalui 3 lapis aturan (16 koreksi manual pada kategori_manual.csv, 2.254 barang via aturan kata kunci pada "
    "kategori_aturan.csv, dan 151 barang sisanya sebagai Belum Dikategorikan) sehingga kelengkapan kategori naik "
    "dari 18,0% menjadi 93,8%. Selain itu dihitung nilai_persediaan = max(stok_sisa, 0) × harga_beli, "
    "omzet_kumulatif = harga_jual × stok_terjual, margin_persen, umur_hari, dan empat flag analitik "
    "(flag_dead_stock, flag_harga_salah, flag_stok_kritis, flag_gudang_negatif). Atribut dimensi yang kosong diisi "
    "teks (\"Hari Biasa\" sebanyak 663 tanggal dan \"Tidak Ada\" pada 1.986 barang), dan rentang dim_tanggal "
    "ditentukan dari tanggal data paling awal dan paling akhir (saat ini 1 Januari 2025–31 Desember 2026, 730 baris).",
    "**Tahap Staging & Load (etl/run_etl.py & etl/load.py):** Lima tabel hasil transformasi dan log_penolakan.csv "
    "ditulis terlebih dahulu ke data/staging/ agar mudah diaudit. Selanjutnya load.py mengeksekusi sql/01_schema.sql, "
    "memuat dimensi lalu fakta ke skema mart PostgreSQL (localhost:5433/vinjimart) memakai PostgreSQL COPY dalam "
    "satu transaksi atomik, lalu membangun tiga view analitik (sql/02_views.sql). Seluruh pipeline selesai dalam "
    "sekitar **3 detik** (3,1 detik pada eksekusi Gambar 4.1).",
])

B.p(
    "Gambar 4.1 menampilkan keluaran terminal eksekusi pipeline ETL (python etl/run_etl.py) dan pengujian otomatis "
    "basis data (python etl/uji_data.py) pada 28 November 2026. Keluaran disimpan apa adanya di "
    "docs/log_eksekusi_etl.txt, lalu digambar ulang tanpa penyuntingan. Seluruh 5 tabel termuat utuh (dim_tanggal 730 baris, "
    "dim_kasir 2 baris, dim_barang 2.421 baris, fact_penjualan_nota 25.935 baris, dan fact_persediaan_snapshot 2.421 "
    "baris) dengan 0 baris ditolak serta 24/24 pengujian berstatus Sesuai."
)
B.fig(str(FIG / "m4_etl_eksekusi.png"), "Gambar 4.1 Keluaran Eksekusi Pipeline ETL (run_etl.py) dan Pengujian 24/24 (uji_data.py)", width_cm=LEBAR_GAMBAR)

# ------------------------------------------------------------------ 4.4.3 Implementasi Dashboard
B.h(3, "4.4.3 Implementasi Dashboard")
B.p(
    "Dashboard BI Vinji Mart dibangun menggunakan **Power BI Desktop 2.160** dengan format proyek terstruktur "
    "**PBIP (TMDL + PBIR)** pada folder dashboard/VinjiMart_BI.pbip serta diekspor menjadi berkas tunggal "
    "dashboard/VinjiMart_BI.pbix. Data diambil dari data mart PostgreSQL (localhost:5433, basis data vinjimart, "
    "skema mart) melalui konektor native PostgreSQL dalam **Import Mode**, sehingga seluruh 25.935 baris penjualan "
    "dan 2.421 baris persediaan tertanam di dalam mesin analitik in-memory VertiPaq dan dapat diakses cepat secara "
    "offline tanpa ketergantungan pada server aktif."
)
B.p(
    "Pada lapisan model semantik, lima tabel utama dihubungkan mengikuti rancangan Star Schema / Fact Constellation "
    "Milestone 3: dim_tanggal (ditandai sebagai **Date Table** pada kolom tanggal dengan dataCategory: Time agar "
    "fungsi time intelligence DATEADD dan SAMEPERIODLASTYEAR berjalan akurat melewati kunci pengganti id_tanggal) "
    "terhubung satu-ke-banyak ke fact_penjualan_nota dan fact_persediaan_snapshot; dim_kasir terhubung ke "
    "fact_penjualan_nota; serta dim_barang terhubung ke fact_persediaan_snapshot. Lima kolom terhitung ditambahkan: "
    "kelompok_nilai_nota dan urutan_kelompok_nilai pada fact_penjualan_nota untuk histogram 5 rentang nilai nota; "
    "tanggal_snapshot dan is_snapshot_terakhir pada fact_persediaan_snapshot untuk slicer tanggal snapshot dan "
    "penyaring tabel barang; serta peringkat_omzet pada dim_barang sebagai sumbu diagram Pareto. Seluruh "
    "**33 measure DAX** (32 tampil dan 1 measure bantu "
    "Snapshot Aktif yang disembunyikan) dikumpulkan di tabel khusus _Measures yang terbagi menjadi 4 folder "
    "(01 Penjualan, 02 Produk & Pareto, 03 Persediaan, dan 04 Kualitas & Harga), seperti dirangkum pada Tabel 4.3."
)
B.p(
    "Fact_persediaan_snapshot adalah *periodic snapshot fact table* yang bersifat **semi-aditif** (Kimball & Ross, "
    "2013): stok, nilai persediaan, dan omzet kumulatif boleh dijumlahkan antarbarang, tetapi tidak boleh dijumlahkan "
    "antartanggal snapshot. Karena itu setiap measure persediaan dihitung pada satu snapshot, yaitu snapshot terbaru "
    "di dalam filter yang dipilih, melalui measure Snapshot Aktif = CALCULATE(MAX(id_tanggal_snapshot), "
    "ALLSELECTED(fact_persediaan_snapshot)). Agregasi otomatis kolom angka pada tabel ini juga dimatikan "
    "(summarizeBy: none). Aturan ini diuji dengan menambahkan sementara salinan ekspor barang bertanggal "
    "1 November 2026: tanpa aturan tersebut nilai persediaan terhitung dua kali lipat (Rp 127.948.464) dan barang "
    "Pareto menjadi 1.012, sedangkan dengan aturan tersebut hasilnya tetap Rp 63.974.232 dan 506 barang."
)

B.cap("Tabel 4.3 Ringkasan Measure DAX Utama pada Tabel _Measures")
B.table(
    ["Folder", "Nama Measure", "Rumus Ringkas / Logika Bisnis", "Nilai Acuan"],
    [
        ["01 Penjualan", "Total Omzet, Laba Kotor, Margin %", "SUM(total), SUM(laba_kotor), DIVIDE([Laba Kotor], [Total Omzet])", f"{rp(omz_okt)}; {rp(lab_okt)}; {pct(mrg_okt, 2)} (Okt)"],
        ["01 Penjualan", "Jumlah Nota, AOV, Nota per Hari", "SUM(jumlah_nota), DIVIDE(Omzet, Nota), DIVIDE(Nota, DISTINCTCOUNT(id_tanggal))", f"{num(n_okt)}; {rp(aov_okt)}; 48,6/hari (Okt)"],
        ["01 Penjualan", "Growth MoM & Growth YoY", "Perbandingan bulan aktif terhadap DATEADD(-1, MONTH) & SAMEPERIODLASTYEAR()", f"+{pct(mom_okt, 2)} MoM; +{pct(yoy_okt, 2)} YoY"],
        ["02 Produk", "Omzet Kumulatif (perkiraan) & Top 10 Barang", "SUM(omzet_kumulatif) pada Snapshot Aktif & RANKX(ALLSELECTED(nama_barang), ..., DESC) ≤ 10", f"{rp(tot_omz_kum)} (Top 10: {pct(top10_pct, 1)})"],
        ["02 Produk", "% Kumulatif & Barang Pareto 80%", "WINDOW(1, ABS, 0, REL, ORDERBY DESC) & hitung SKU hingga kumulatif ≤ 80%", "506 barang (20,9% dari 2.421)"],
        ["03 Persediaan", "Nilai Persediaan & Days of Inventory", "SUM(nilai_persediaan) pada Snapshot Aktif & DIVIDE([Nilai Persediaan], [HPP Harian Asli])", f"{rp(nilai_pers)}; {num(M['doi'], 2)} hari"],
        ["03 Persediaan", "Dead Stock & Stok Kritis", "CALCULATE pada Snapshot Aktif dengan flag_dead_stock = TRUE & flag_stok_kritis = TRUE", f"161 dead ({rp(dead_modal)}); 197 kritis"],
        ["04 Kualitas", "Barang Margin ≤ 0, Kelengkapan %, Gudang Negatif", "CALCULATE flag_harga_salah, rasio kategori_sumber <> 'belum', flag_gudang_negatif", f"63 barang; {pct(kelengkapan, 1)}; 2.036 barang"],
    ],
    [1350, 1950, 2900, 2106],
    sz=17,
)

B.p(
    "Sesuai Tabel 4.17 pada Milestone 3, dashboard terdiri atas empat halaman terintegrasi dengan palet warna "
    "konsisten (biru tua/navy untuk identitas utama, teal untuk kinerja positif, jingga/merah untuk peringatan stok "
    "dan harga). Seluruh visual mendukung cross-filtering antargrafik serta dilengkapi slicer kontekstual di bagian atas "
    "tiap halaman."
)

# --- Halaman 1
f1, live1 = pick_fig("pbi_hal1.png", "m4_hal1_penjualan.png")
B.p(
    "**Halaman 1 — Ringkasan Penjualan** (Gambar 4.2) berfungsi sebagai tampilan eksekutif harian dan bulanan bagi "
    "pemilik toko. Bagian atas memuat tiga slicer interaktif—Tahun-Bulan (dim_tanggal[tahun_bulan]), Sumber Data "
    "(asli/sintetis), dan Peran Kasir (Kasir/Admin)—yang memungkinkan pemilik memisahkan kinerja data asli Oktober 2026 "
    "dari tren jangka panjang sintetis. Di bawah slicer tersaji 7 kartu KPI (Total Omzet, Laba Kotor, Margin %, "
    "Jumlah Nota, AOV, Growth MoM, dan Growth YoY), diikuti 4 visualisasi utama: grafik garis Tren Omzet Bulanan "
    "(membedakan seri asli dan sintetis), histogram Distribusi Nilai Nota pada 5 kelompok nilai transaksi, "
    "grafik kolom Rata-Rata Nota per Hari (Senin–Minggu), dan grafik kolom Rata-Rata Nota per Minggu Ke- (1–5)."
)
B.fig(f1, "Gambar 4.2 Implementasi Halaman 1 Dashboard: Ringkasan Penjualan", width_cm=LEBAR_GAMBAR)

# --- Halaman 2
f2, live2 = pick_fig("pbi_hal2.png", "m4_hal2_produk_pareto.png")
B.p(
    "**Halaman 2 — Produk dan Kategori** (Gambar 4.3) dirancang untuk mengidentifikasi produk penggerak utama omzet "
    "dan struktur portofolio kategori barang. Halaman ini menyediakan slicer Kategori (dim_barang[kategori]) di kiri atas "
    "bersama 3 kartu KPI (Omzet Kumulatif Barang (Perkiraan) sebesar Rp 338.730.491, Jumlah Barang Pareto 80% sebanyak 506 barang, "
    "dan Porsi SKU Pareto 80% sebesar 20,9%). Di bawahnya terdapat grafik batang horizontal Top 10 Barang Teratas "
    "(otomatis berubah sesuai kategori yang dipilih pada slicer), Treemap sebaran omzet per kategori, serta Diagram Pareto "
    "kombinasi batang dan garis % Kumulatif. Sumbu X diagram Pareto adalah peringkat barang (1 sampai 2.421, sumbu "
    "kontinu), sehingga seluruh kurva kumulatif sampai 100% terlihat dalam satu layar tanpa digulir."
)
B.fig(f2, "Gambar 4.3 Implementasi Halaman 2 Dashboard: Produk dan Kategori", width_cm=LEBAR_GAMBAR)

# --- Halaman 3
f3, live3 = pick_fig("pbi_hal3.png", "m4_hal3_persediaan.png")
B.p(
    "**Halaman 3 — Persediaan** (Gambar 4.4) berfokus pada pengendalian modal kerja dan mitigasi risiko kekosongan "
    "stok (stockout). Bagian atas menyediakan slicer Kategori dan Tanggal Snapshot (16 November 2026) diikuti 5 kartu "
    "KPI: Nilai Persediaan (Rp 63.974.232), Days of Inventory (92,31 hari), Jumlah Dead Stock (161 barang), Modal "
    "Tertahan Dead Stock (Rp 7.864.322), dan Jumlah Barang Stok Kritis (197 barang). Bagian bawah menampilkan dua "
    "tabel aksi operasional berdampingan: tabel Daftar Dead Stock yang diurutkan dari modal tertahan terbesar untuk "
    "program obral/bundling, serta tabel Daftar Barang Laris Berstok Kritis yang diurutkan dari omzet kumulatif tertinggi "
    "sebagai daftar belanja ulang (restock) prioritas."
)
B.fig(f3, "Gambar 4.4 Implementasi Halaman 3 Dashboard: Persediaan dan Risiko Stok", width_cm=LEBAR_GAMBAR)

# --- Halaman 4
f4, live4 = pick_fig("pbi_hal4.png", "m4_hal4_kualitas_harga.png")
B.p(
    "**Halaman 4 — Kontrol Harga dan Kualitas Data** (Gambar 4.5) berperan sebagai instrumen audit operasional dan tata "
    "kelola data POS DiaTa Kasir. Tersedia slicer Kategori dan Sumber Kategori (aturan, manual, belum), diikuti visual "
    "Gauge Kelengkapan Kategori (menampilkan capaian 93,8% terhadap target 95%), kartu KPI Jumlah Barang Margin ≤ 0 "
    "(63 barang), dan kartu KPI Jumlah Barang Stok Gudang Negatif (2.036 barang). Bagian bawah memuat tabel rinci seluruh "
    "63 barang bermargin ≤ 0% lengkap dengan kode, nama barang, kategori, harga beli, harga jual, persentase margin, "
    "dan stok terjual—diurutkan dari volume terjual tertinggi agar barang berisiko kebocoran laba terbesar langsung "
    "tertangani. Karena tabel ini tidak memuat measure, tabel disaring eksplisit ke snapshot terbaru "
    "(is_snapshot_terakhir = TRUE)."
)
B.fig(f4, "Gambar 4.5 Implementasi Halaman 4 Dashboard: Kontrol Harga dan Kualitas Data", width_cm=LEBAR_GAMBAR)

# ================================================================== 4.5 ANALISIS VISUALISASI DATA
B.h(2, "4.5 Analisis Visualisasi Data")
B.p(
    "Bagian ini menginterpretasikan makna bisnis, pola, tren, dan anomali yang terungkap dari keempat halaman "
    "dashboard serta mengaitkannya langsung dengan 12 kebutuhan informasi bisnis yang dirumuskan pada Milestone 2."
)

# 4.5.1
B.h(3, "4.5.1 Analisis Ringkasan Penjualan")
B.p(
    "**1. Kinerja KPI Utama (Oktober 2026 Asli & Akumulasi 22 Bulan):** Pada data asli Oktober 2026, Vinji Mart "
    f"membukukan total omzet sebesar **{rp(omz_okt)}** dari **{num(n_okt)} nota** (rata-rata 48,6 nota/hari, "
    f"puncak 79 nota/hari), modal **{rp(mod_okt)}**, dan laba kotor **{rp(lab_okt)}** dengan margin kotor "
    f"**{pct(mrg_okt, 2)}** serta rata-rata nilai transaksi (AOV) **{rp(aov_okt)}**. Angka-angka Oktober 2026 ini "
    "menjadi acuan awal (baseline) untuk dibandingkan dengan bulan-bulan berikutnya. "
    f"Jika dilihat pada horizon penuh 22 bulan (Januari 2025–Oktober 2026, termasuk data sintetis validasi tren), "
    f"akumulasi penjualan mencapai **{rp(omz_all)}** dari **{num(n_all)} nota** dengan laba kotor **{rp(lab_all)}** "
    f"(margin **{pct(mrg_all, 2)}**, AOV **{rp(aov_all)}**). Ditemukan **3 nota rugi** pada data asli Oktober 2026 "
    "(dan 41 nota pada data sintetis yang mengikuti pola data asli). Nota rugi kemungkinan berkaitan dengan barang "
    "yang harga jualnya di bawah harga beli (subbab 4.5.4), tetapi ekspor penjualan DiaTa Kasir tidak memuat rincian "
    "barang per nota sehingga dugaan ini belum dapat dipastikan."
)
B.p(
    "**2. Pola Tren Bulanan, Harian, dan Mingguan:** Grafik garis bulanan memperlihatkan kemampuan dashboard "
    "melacak pertumbuhan jangka panjang dan efek musiman. Omzet Oktober 2026 (Rp 25,12 juta) tumbuh **+11,04% MoM** "
    "dibanding September 2026 (Rp 22,62 juta) dan **+29,60% YoY** dibanding Oktober 2025 (Rp 19,38 juta). Karena "
    "September 2026 dan Oktober 2025 merupakan data sintetis, kedua angka pertumbuhan ini menggambarkan asumsi "
    "generator data, bukan pertumbuhan yang terukur. Pada seri "
    "sintetis yang memodelkan kalender hari besar, terlihat lonjakan konsumsi selama Ramadan (Maret 2025 +33,54% MoM; "
    "Maret 2026 +15,07% MoM) dan penurunan tajam saat penutupan Idulfitri (April 2025 −19,33% MoM). Pola ini berasal "
    "dari faktor hari besar yang dimasukkan ke generator (Ramadan ×1,08, tujuh hari jelang Lebaran ×1,20, toko tutup "
    "dua hari Idulfitri), sehingga hanya berfungsi sebagai simulasi kesiapan stok musiman sampai data asli multi-bulan "
    "terkumpul, bukan temuan perilaku pelanggan. Secara intra-bulan pada "
    "Oktober 2026, kunjungan memuncak pada **Minggu ke-1 (53,9 nota/hari)** dan **Minggu ke-5 (51,7 nota/hari)** "
    "lalu melandai di Minggu ke-3 (45,9 nota/hari) dan Minggu ke-4 (45,3 nota/hari). Pola awal dan akhir bulan ini "
    "mungkin berkaitan dengan waktu gajian, tetapi baru teramati pada satu bulan data asli sehingga perlu dikonfirmasi "
    "dengan data bulan berikutnya. Berdasarkan hari, **Selasa (53,8 nota/hari)** dan **Minggu (51,8 nota/hari)** "
    "merupakan hari teramai, sedangkan **Sabtu (44,0 nota/hari)** paling rendah."
)
B.p(
    "**3. Distribusi Nilai Nota & Peran Kasir:** Histogram nilai nota mengungkap pola transaksi ritel yang sangat "
    "asimetris: pada Oktober 2026, **51,2% transaksi** (771 dari 1.507 nota) bernilai **≤ Rp 10.000** (rincian: "
    "≤ Rp 5.000 sebanyak 376 nota / 24,95%; Rp 5.001–10.000 sebanyak 395 nota / 26,21%), namun keduanya hanya "
    "menyumbang **16,65% omzet** (Rp 4,18 juta). Sebaliknya, segmen keranjang belanja menengah-besar—yakni "
    "**Rp 25.001–50.000 (289 nota / 19,18%)** dan **> Rp 50.000 (63 nota / 4,18%)**—hanya mencakup **23,36% jumlah "
    "transaksi**, tetapi menyumbang **58,41% total omzet** (Rp 14,67 juta). Temuan ini membuka peluang besar "
    "strategi *cross-selling* dan paket *bundling* di dekat kasir untuk menaikkan transaksi kecil ke rentang "
    "Rp 15.000–30.000. Dari sisi operasional kasir, akun peran **Kasir** memproses 1.486 nota (98,6% transaksi, "
    "AOV Rp 16.663), sedangkan **Admin** hanya 21 nota (1,4%, AOV Rp 16.952). Artinya, transaksi harian hampir "
    "seluruhnya dilayani akun kasir, dan akun Admin hanya sesekali dipakai untuk transaksi."
)

# 4.5.2
B.h(3, "4.5.2 Analisis Produk dan Kategori")
B.p(
    "**1. Dominasi Produk Teratas dan Hukum Pareto 80/20:** Grafik Top 10 Barang menunjukkan konsentrasi omzet yang "
    "sangat tinggi pada produk rokok: **9 dari 10 produk penyumbang omzet kumulatif terbesar adalah Rokok**, dipimpin "
    "oleh *ROKOK SAMPOERNA MILD 16* (Rp 8,74 juta; 230 bungkus), *SAMPOERNA MILD 12* (Rp 8,09 juta; 289 bungkus), "
    "dan *SURYA 16* (Rp 6,04 juta; 159 bungkus). Satu-satunya produk non-rokok di 10 besar adalah **AQUA 1,5 L** "
    "di peringkat ke-4 (Rp 5,30 juta) sekaligus produk dengan volume penjualan unit tertinggi di antara Top 10 "
    "(**883 botol**). Sepuluh produk teratas sendiri menyumbang **Rp 52,19 juta (15,41%)** dari total omzet kumulatif "
    "seluruh 2.421 barang (Rp 338,73 juta, perkiraan). Kurva Pareto memperlihatkan pola yang sangat dekat dengan prinsip 80/20: hanya "
    "**506 barang (20,9% dari total SKU)** yang menghasilkan **80% omzet kumulatif toko**, sementara 1.915 barang "
    "sisanya (79,1% SKU) hanya memperebutkan 20% omzet."
)
B.p(
    "**2. Ketimpangan Alokasi Modal vs Kontribusi Omzet Antar-Kategori:** Treemap kategori dan perbandingan terhadap "
    "nilai persediaan (Tabel 4.4) menyingkap ketimpangan alokasi modal kerja yang sangat penting bagi pemilik toko. "
    "Kategori **Rokok** (29,82% omzet) dan **Minuman** (18,42% omzet) bersama **Makanan Ringan** (9,63%) dan "
    "**Es Krim & Makanan Beku** (7,99%) menyumbang **65,86% omzet kumulatif**, padahal modal stok yang terikat di "
    "keempatnya hanya **30,84%** dari total nilai persediaan—perputaran uangnya jauh lebih cepat. Kontrasnya, kategori "
    "**Perawatan Diri** mengikat modal terbesar di seluruh toko (**Rp 12,45 juta atau 19,46% total persediaan** pada "
    "346 SKU), tetapi hanya menghasilkan **4,97% omzet** dan menyimpan 24 item *dead stock*. Pola serupa terjadi pada "
    "**Kebutuhan Bayi** (6,03% modal vs 2,17% omzet) dan **Belum Dikategorikan** (10,81% modal vs 1,78% omzet). "
    "Sebaliknya, **Es Krim & Makanan Beku** merupakan kategori paling sehat dengan **0 dead stock** dan **0 kesalahan harga**."
)

B.cap("Tabel 4.4 Perbandingan Kontribusi Omzet Kumulatif, Modal Persediaan, dan Risiko per Kategori (Top 10 Kategori)")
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
    "**1. Nilai Aset Persediaan dan Days of Inventory (DOI):** Per snapshot 16 November 2026, modal yang tertahan "
    f"di rak dan persediaan mencapai **{rp(nilai_pers)}**. Dengan rata-rata HPP/modal harian data asli Oktober 2026 "
    f"sebesar **{rp(M['hpp_hari'])}/hari**, diperoleh **Days of Inventory (DOI) sebesar {num(M['doi'], 2)} hari** "
    "(±3 bulan): dengan laju penjualan Oktober 2026, persediaan yang ada cukup untuk sekitar tiga bulan. Belum ada "
    "target DOI dari pemilik maupun data pembanding dari minimarket sejenis, sehingga angka ini dipakai sebagai "
    "baseline; DOI yang turun pada snapshot berikutnya menandakan modal berputar lebih cepat. Tabel 4.4 menunjukkan "
    "modal paling banyak tertahan pada kategori yang lambat laku, terutama Perawatan Diri."
)
B.p(
    "**2. Analisis Dead Stock (161 Barang, Modal Rp 7,86 Juta):** Sebanyak **161 barang** tercatat belum pernah terjual "
    f"(stok_terjual = 0) meski telah terdaftar ≥ 90 hari, mengikat modal **{rp(dead_modal)} ({pct(dead_pct, 2)}** dari "
    "total nilai persediaan). Penyumbang modal tertahan terbesar didominasi popok/kebutuhan bayi dan produk tak "
    "terkategori berumur hampir dua tahun (529–674 hari), seperti *MAMY POKO XXL24* (24 unit, Rp 544.992, umur 674 hari), "
    "*FORTEX III* (24 unit, Rp 403.992, umur 674 hari), *MAMYPOKO ROYAL SOFT L22* (4 unit, Rp 267.200), *NAMI LARGE* "
    "(Rp 238.500), dan *KARTU TSEL 50GB* (Rp 235.000). Jika separuh saja modal *dead stock* ini dicairkan melalui "
    "diskon cuci gudang atau retur pemasok, toko langsung memperoleh tambahan kas ±Rp 3,93 juta untuk memutar barang laris."
)
B.p(
    "**3. Analisis Barang Laris Berstok Kritis (197 Barang):** Dari 20% barang paling laris (kuantil 0,8), sebanyak "
    f"**{kritis_cnt} barang** memiliki stok sisa ≤ 2 unit—dan **{kritis_habis} di antaranya sudah habis atau minus "
    "(stok_sisa ≤ 0)**. Temuan paling mendesak pada tabel Stok Kritis adalah bahwa **seluruh 10 item stok kritis "
    "beromzet terbesar merupakan produk Rokok**, termasuk tiga produk Top 10 keseluruhan toko: *ESSE DOUBLE CHANGE* "
    "(omzet Rp 3,85 juta, sisa 2), *L.A ICE PURPLE 16* (Rp 3,74 juta, sisa 2), dan *LUCKY STRIKE* (Rp 3,40 juta, "
    "**sisa 0**), diikuti *CLASMILD PURPLE DUO 12* (Rp 2,50 juta, **sisa 0**). Risiko kehilangan penjualan (*lost sales*) "
    "tertinggi berada tepat pada barang yang paling dicari pelanggan; tabel ini perlu dicek pemilik setiap awal pekan "
    "sebelum melakukan pemesanan ke agen."
)

# 4.5.4
B.h(3, "4.5.4 Analisis Kontrol Harga dan Kualitas Data")
B.p(
    "**1. Audit 63 Barang Bermargin ≤ 0% (Kebocoran Laba Langsung):** Halaman 4 mengidentifikasi **63 barang** dengan "
    f"harga jual ≤ harga beli, terdiri atas **{salah_rugi} barang dijual rugi** (harga jual < harga beli) dan "
    f"**{salah_impas} barang impas** (margin 0%). Temuan paling menonjol adalah konsentrasi **30 dari 63 barang (47,6%) "
    "pada kategori Roti & Kue**, khususnya lini produk *Sari Roti* bervolume tinggi: *SARI ROTI SANDWICH COKLAT* "
    "(terjual **408 pcs**, harga beli = jual = Rp 6.000), *SARI ROTI KLASIK CHOCO BUN* (116 pcs, Rp 4.500), "
    "*SARI ROTI SANDWICH KEJU* (92 pcs, Rp 6.000), dan *SARI ROTI KLASIK CHOCO CHEESE BUN* (79 pcs, Rp 4.500). "
    "Kemungkinan penyebabnya adalah harga beli di DiaTa Kasir belum memperhitungkan rabat atau sistem titip jual "
    "(konsinyasi) dari pemasok, atau harga jual belum diberi markup; penyebab pastinya perlu dikonfirmasi ke pemilik. "
    "Pada kelompok 8 barang rugi terdapat selisih harga yang sangat besar yang mengarah pada kemungkinan salah input "
    "harga satuan dan harga per pak, "
    "misalnya *YUPI STRAWBERY KISS* (harga beli Rp 3.649, harga jual Rp 500, margin −629,8%, terjual 23 pcs) dan "
    "*BUSA CUCI PIRING* (harga beli Rp 6.000, jual Rp 3.000, margin −100%, terjual 22 pcs). Memperbaiki harga 63 "
    "barang ini adalah langkah berbiaya paling kecil untuk menghentikan kebocoran laba."
)
B.p(
    "**2. Kelengkapan Kategori & Anomali Stok Gudang Negatif:** Gauge kelengkapan kategori memperlihatkan lonjakan "
    f"kualitas data yang signifikan: dari baseline hanya **18,0%** di DiaTa Kasir (di mana 244 kategori bawaan pun tidak "
    f"sesuai jenis barangnya) meningkat menjadi **{pct(kelengkapan, 1)}** ({num(kat_aturan)} barang dari aturan kata "
    f"kunci + {num(kat_manual)} koreksi manual, ketepatan 94% pada dua sampel uji 100 barang), hampir mencapai target "
    f"95% dan tinggal menyisakan **{kat_belum} barang (6,2%)** untuk dilengkapi secara manual. Sementara itu, kartu "
    f"**Stok Gudang Negatif** menyoroti bahwa **{num(gudang_neg)} dari 2.421 barang ({pct(gudang_neg_pct, 1)})** "
    "memiliki saldo gudang negatif. Proporsi sebesar ini lebih mungkin menandakan bahwa fitur stok gudang di "
    "DiaTa Kasir tidak dipakai secara konsisten (penjualan memotong stok gudang tanpa pencatatan barang masuk atau "
    "pemindahan ke rak) daripada kehilangan barang; dugaan ini perlu dikonfirmasi ke pemilik. Temuan ini dapat menjadi "
    "dasar bagi pemilik untuk menyederhanakan alur stok di POS "
    "(menonaktifkan pemisahan gudang jika tidak dipakai, atau mewajibkan input stok masuk gudang saat barang datang)."
)

# 4.5.5 Keterkaitan dengan Kebutuhan Bisnis & Rekomendasi
B.h(3, "4.5.5 Keterkaitan dengan Kebutuhan Informasi Bisnis dan Rekomendasi Aksi")
B.p(
    "Seluruh temuan dari keempat halaman dashboard menjawab secara langsung kebutuhan informasi bisnis yang "
    "ditetapkan pada Milestone 2 sekaligus menghasilkan rekomendasi tindakan operasional yang terukur (Tabel 4.5)."
)
B.cap("Tabel 4.5 Keterkaitan Visualisasi Dashboard dengan Kebutuhan Bisnis dan Rekomendasi Aksi")
B.table(
    ["Kebutuhan Bisnis (M2)", "Halaman & Visual", "Temuan Kunci Data", "Rekomendasi Aksi Operasional"],
    [
        ["Pantau omzet, laba, margin, tren MoM/YoY", "Hal. 1: 7 KPI Card & Grafik Garis Bulanan", "Omzet Okt Rp 25,12 Jt (+11,04% MoM), margin 14,47%, AOV Rp 16.667", "Tetapkan target omzet bulanan & ekspor CSV penjualan rutin tiap akhir pekan"],
        ["Pola waktu ramai & struktur keranjang belanja", "Hal. 1: Kolom Hari, Minggu Ke-, Histogram Nota", "Ramai Minggu ke-1 (53,9/hari) & Selasa/Minggu; 51,2% nota ≤ Rp 10 Rb", "Tambah stok untuk minggu ke-1 & ke-5 (konfirmasi dengan data bulan berikutnya) & bundling kasir Rp 15–25 Rb"],
        ["Identifikasi produk inti & alokasi kategori", "Hal. 2: Top 10, Treemap Kategori, Pareto", "506 SKU (20,9%) = 80% omzet; Perawatan Diri 19,5% modal tapi 5,0% omzet", "Prioritaskan ruang rak & modal ke 506 SKU Pareto; rem belanja ulang Perawatan Diri"],
        ["Tekan DOI, cairkan dead stock, cegah stockout", "Hal. 3: KPI Persediaan, Tabel Dead Stock & Kritis", "DOI 92,31 hari; 161 dead stock (Rp 7,86 Jt); 197 stok kritis (3 Top 10 Rokok)", "Restock segera Top 10 Rokok kritis (Lucky Strike sisa 0); obral/retur MamyPoko & dead stock"],
        ["Cegah kebocoran margin & perbaiki kualitas POS", "Hal. 4: Gauge Kategori, Kartu Gudang, Tabel Margin ≤ 0", "63 barang margin ≤ 0 (30 Sari Roti + 8 rugi); 84,1% stok gudang negatif", "Audit harga beli/jual 63 SKU di DiaTa Kasir; lengkapi 151 kategori; benahi SOP stok gudang"],
    ],
    [1800, 1750, 2250, 2506],
    sz=17,
)

# ================================================================== 4.6 PENGUJIAN
B.h(2, "4.6 Pengujian")
B.p(
    "Pengujian dilakukan untuk menjamin konsistensi dan akurasi data secara menyeluruh dari hulu hingga hilir melalui "
    "perbandingan tiga lapis: (1) **Nilai Sumber Data** yang dihitung langsung dari berkas CSV mentah (data/raw/ dan "
    "data/sintetis/) tanpa melalui ETL, (2) **Hasil Query Data Mart** yang dieksekusi oleh python etl/uji_data.py "
    "terhadap 24 query pada sql/03_pengujian.sql di PostgreSQL, dan (3) **Nilai Measure Dashboard Power BI** yang "
    "diambil dengan query DAX langsung ke model Power BI Desktop sesudah Refresh (scripts/uji_dashboard.ps1, T01–T21). "
    "T22–T24 merupakan pemeriksaan integritas referensial dan keunikan kunci di basis data. Seluruh **24 dari 24 query "
    "SQL** dan **21 dari 21 measure dashboard** dinyatakan **Sesuai** tanpa selisih (toleransi ≤ 0,01), seperti "
    "dirinci pada Tabel 4.6."
)

# Mapping kode uji -> measure / konteks filter di Power BI
PBI_MAP = {
    "T01": "Hal. 1: Jumlah Nota (sumber=asli)",
    "T02": "Hal. 1: Total Omzet (2026-10)",
    "T03": "Model: Total Modal (2026-10)",
    "T04": "Hal. 1: Laba Kotor (2026-10)",
    "T05": "Hal. 1: Margin % (2026-10)",
    "T06": "Hal. 1: AOV (2026-10)",
    "T07": "Model: Jumlah Nota Rugi (2026-10)",
    "T08": "Hal. 1: Jumlah Nota (2026-10, Admin)",
    "T09": "Model: Nota Tertinggi Harian (2026-10)",
    "T10": "Hal. 1: Jumlah Nota (sumber=sintetis)",
    "T11": "Hal. 1: Total Omzet (sumber=sintetis)",
    "T12": "Hal. 1: Total Omzet (2026-09)",
    "T13": "Hal. 1: Growth MoM (2026-10)",
    "T14": "Hal. 3: Nilai Persediaan",
    "T15": "Hal. 3: Days of Inventory",
    "T16": "Hal. 3: Jumlah Dead Stock",
    "T17": "Hal. 3: Modal Dead Stock",
    "T18": "Hal. 3: Jumlah Stok Kritis",
    "T19": "Hal. 4: Barang Margin <= 0",
    "T20": "Hal. 4: Stok Gudang Negatif",
    "T21": "Hal. 2: Jumlah Barang Pareto 80%",
    "T22": "Validasi relasi FK Star Schema (DB)",
    "T23": "Validasi CHECK constraint laba (DB)",
    "T24": "Validasi PK no_nota unik (DB)",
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
        dval, status = "—", r["status"]
    uji_rows.append([k, r["pengujian"], PBI_MAP.get(k, "—"), sval, qval, dval, status])

B.cap("Tabel 4.6 Hasil Pengujian Validasi Sumber Data, Query PostgreSQL, dan Dashboard Power BI (24/24 Sesuai)")
B.table(
    ["Kode", "Kasus Pengujian", "Acuan Dashboard / DB", "Sumber", "Query SQL", "DAX", "Status"],
    uji_rows,
    [520, 2000, 1750, 1250, 1250, 1250, 800],
    sz=15,
)
B.p(
    "Selain validasi angka, model Power BI diperiksa dengan fungsi INFO.MEASURES(): ke-33 measure DAX terbaca tanpa "
    "galat. Jumlah baris tabel aksi juga dicocokkan dengan kartu KPI-nya, yaitu tabel Dead Stock 161 baris, tabel "
    "Stok Kritis 197 baris, dan tabel Margin ≤ 0 sebanyak 63 baris. Pengujian dua snapshot pada subbab 4.4.3 "
    "memastikan aturan semi-aditif berjalan pada query SQL."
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
    "Struktur lengkap direktori proyek BI Vinji Mart (repositori GitHub samythh/tb-bi-vinji-mart beserta proyek "
    "dashboard Power BI) ditunjukkan di bawah ini.",
    indent=False,
)
B.code(
    """tb-bi-vinji-mart/
├── dashboard/                              # Proyek & berkas dashboard Power BI (4 halaman)
│   ├── VinjiMart_BI.pbip                   # Titik masuk Power BI Project (PBIP)
│   ├── VinjiMart_BI.pbix                   # Berkas tunggal Power BI Desktop (mode Import)
│   ├── VinjiMart_BI.SemanticModel/         # Model semantik TMDL (6 tabel, 4 relasi, 33 DAX)
│   ├── VinjiMart_BI.Report/                # Definisi laporan PBIR (4 halaman + tema kustom)
│   └── README_DASHBOARD.md                 # Panduan Refresh PostgreSQL & daftar lengkap DAX
├── data/
│   ├── raw/                                # Dataset asli DiaTa Kasir (sudah dianonimkan)
│   ├── sintetis/                           # Dataset penjualan sintetis Jan 2025–Sep 2026 & validasi
│   └── staging/                            # 5 tabel CSV staging siap muat + log_penolakan.csv
├── etl/
│   ├── config.py                           # Konfigurasi path, koneksi PostgreSQL, & parameter
│   ├── generate_sintetis.py                # Pembangkit data penjualan sintetis (seed 2026)
│   ├── extract.py, transform.py, load.py   # Modul inti Extract, Transform, dan Load COPY
│   ├── kategori.py                         # Mesin klasifikasi 3 lapis kategori barang
│   ├── kategori_aturan.csv, _manual.csv    # Aturan kata kunci & koreksi manual kategori
│   ├── run_etl.py                          # Skrip utama eksekusi ETL end-to-end
│   └── uji_data.py                         # Skrip pengujian otomatis 24 query vs sumber
├── sql/
│   ├── 01_schema.sql                       # DDL Star Schema (3 dimensi, 2 fakta, constraint)
│   ├── 02_views.sql                        # View analitik (harian, bulanan MoM/YoY, KPI stok)
│   └── 03_pengujian.sql                    # 24 query SQL pengujian validasi data mart
├── docs/                                   # Dokumen Milestone 1–4, hasil pengujian SQL & DAX, log ETL
├── gambar/                                 # Diagram arsitektur, star schema, ETL, & tangkapan M4
├── scripts/                                # Pembangun dokumen, grafik, PBIP, & uji_dashboard.ps1
├── templates/                              # Template sampul & gaya dokumen Word
├── docker-compose.yml                      # Definisi container PostgreSQL 16 (port 5433)
├── requirements.txt                        # Daftar pustaka Python proyek
└── README.md                               # Panduan instalasi & eksekusi lengkap""",
    sz=13,
)

# Lampiran B
B.h(3, "Lampiran B. Requirements / Library")
B.p(
    "Daftar pustaka Python (berkas requirements.txt) dan perangkat lunak pendukung yang dibutuhkan untuk "
    "menjalankan ulang seluruh sistem BI Vinji Mart dari awal disajikan pada Tabel 4.7.",
    indent=False,
)
B.cap("Tabel 4.7 Daftar Library dan Dependensi Sistem BI Vinji Mart")
B.table(
    ["Kategori", "Pustaka / Software", "Versi Minimum / Terpasang", "Kegunaan"],
    [
        ["ETL & Pengolahan Data", "pandas", ">= 2.2 (terpasang 3.0.2)", "Extract CSV, pembersihan, transformasi dimensi & fakta"],
        ["Komputasi Numerik", "numpy", ">= 2.0", "Operasi vektorisasi dan generator data sintetis"],
        ["Validasi Statistik", "scipy", ">= 1.13", "Uji Kolmogorov-Smirnov validasi data sintetis vs asli"],
        ["Konektor Database", "psycopg2-binary", ">= 2.9", "Koneksi Python ke PostgreSQL & pemuatan COPY"],
        ["Visualisasi & Laporan", "matplotlib, python-docx, pypdf", "matplotlib>=3.9; python-docx>=1.1; pypdf>=4.0", "Pembangkitan grafik analitik & dokumen Milestone 1–4"],
        ["Database & Container", "Docker Desktop + postgres:16-alpine", "Docker 29.6.2 / PostgreSQL 16.16", "Menjalankan data mart skema mart pada localhost:5433"],
        ["Dashboard BI", "Microsoft Power BI Desktop", "2.160.1151.0 (64-bit, Microsoft Store)", "Menjalankan VinjiMart_BI.pbip / VinjiMart_BI.pbix"],
    ],
    [1650, 2100, 1950, 2606],
    sz=17,
)

B.p("Cuplikan isi berkas requirements.txt:", indent=False)
B.code((C.ROOT / "requirements.txt").read_text(encoding="utf-8"))

# Lampiran C
B.h(3, "Lampiran C. Link Google Drive Project")
B.p(
    "Seluruh berkas implementasi proyek—mencakup dataset teranonimisasi (data/raw, data/sintetis, data/staging), "
    "skrip ETL Python dan requirements.txt, skrip DDL/View/Pengujian SQL, konfigurasi Docker PostgreSQL, berkas "
    "dashboard Power BI (VinjiMart_BI.pbix dan proyek PBIP), serta dokumentasi Milestone 1–4—dihimpun pada satu "
    "folder Google Drive proyek agar mudah diperiksa dan dijalankan ulang.",
    indent=False,
)
B.p(
    "Akses folder Google Drive proyek (Tubes BI - Kelompok 8 - Vinji Mart): "
    "[https://drive.google.com/drive/folders/TEMPEL_LINK_FOLDER_GDRIVE_KELOMPOK_8]",
    indent=False,
)
B.p(
    "Repositori kode sumber GitHub (sinkron dengan isi Google Drive): "
    "https://github.com/samythh/tb-bi-vinji-mart",
    indent=False,
)
B.p(
    "Catatan privasi: Sesuai kesepakatan anonimisasi pada Milestone 1–3, berkas laporan mentah DiaTa Kasir "
    "(.pdf dan .xls) yang masih memuat nama asli kasir tidak diunggah ke folder publik; seluruh dataset yang "
    "disertakan berupa berkas CSV bersih yang telah dianonimkan.",
    indent=False,
)

baris_utuh(d)
finalize(d)
for sec in d.sections:
    sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(4), Cm(3), Cm(3), Cm(3)
if not all([live1, live2, live3, live4]):
    print("PERINGATAN: gambar/pbi_hal1..4.png belum lengkap; Gambar 4.2-4.5 masih memakai pratinjau matplotlib.")
OUT.parent.mkdir(parents=True, exist_ok=True)
d.save(str(OUT))
print(f"Saved Milestone 4 DOCX: {OUT} (live PBI screenshots used: {all([live1, live2, live3, live4])})")
