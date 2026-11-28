import os
import sys

import docx
import pandas as pd
from scipy import stats

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'etl'))
from lib import Builder, set_cover, finalize, baris_utuh, rp, num, pct  # noqa: E402
from metrics import M  # noqa: E402
import config as C  # noqa: E402

FIG = sys.argv[1]
OUT = sys.argv[2]
TANGGAL = sys.argv[3] if len(sys.argv) > 3 else '22 November 2026'
BASE = os.path.join(HERE, '..', 'templates', 'template_m1.docx')
PROYEK = 'Implementasi Business Intelligence melalui Dashboard untuk Visualisasi dan Analisis Penjualan, Produk, dan Persediaan pada Vinji Mart'

# ------------------------------------------------------------------ angka dari hasil ETL
ST = C.STAGING
dbar = pd.read_csv(ST / 'dim_barang.csv', dtype={'kode_barang': str})
dtgl = pd.read_csv(ST / 'dim_tanggal.csv')
fpj = pd.read_csv(ST / 'fact_penjualan_nota.csv', dtype={'no_nota': str})
fps = pd.read_csv(ST / 'fact_persediaan_snapshot.csv')
sin = pd.read_csv(C.FILE_PENJUALAN_SINTETIS, encoding='utf-8-sig', parse_dates=['tanggal'])
aturan = pd.read_csv(C.ROOT / 'etl' / 'kategori_aturan.csv')
manual = pd.read_csv(C.ROOT / 'etl' / 'kategori_manual.csv', dtype=str)
t = M['t']

n_sin, n_asli = len(sin), M['nota']
brg = dbar.merge(fps, on='id_barang')
cak_brg = (dbar.kategori_sumber != 'belum').mean() * 100
cak_omzet = brg.loc[brg.kategori_sumber != 'belum', 'omzet_kumulatif'].sum() / brg.omzet_kumulatif.sum() * 100
asal_ada = dbar.kategori_asal.notna() & (dbar.kategori_asal != 'Tidak Ada')
# kategori DiaTa dipadankan dengan kategori baku yang setara (nama berbeda, isi sama), lalu dihitung
# barang yang kategori lamanya tidak setara dengan kategori hasil aturan; Belum Dikategorikan tidak dinilai
_PANGAN = {'Makanan Ringan', 'Mi Instan', 'Roti & Kue', 'Sembako & Bahan Dapur', 'Es Krim & Makanan Beku',
           'Permen, Cokelat & Jeli', 'Susu & Olahan Susu'}
SETARA = {'ALAT TULIS KANTOR': {'Alat Tulis & Kantor'}, 'MINUMAN': {'Minuman', 'Susu & Olahan Susu'},
          'MAKANAN': _PANGAN, 'PANGAN': _PANGAN, 'SEMBAKO & BAHAN DAPUR': {'Sembako & Bahan Dapur', 'Mi Instan'},
          'ROTI': {'Roti & Kue'}, 'PERAWATAN BADAN': {'Perawatan Diri'}, 'KESEHATAN & OBAT': {'Kesehatan & Obat'},
          'PERLENGKAPAN RUMAH TANGGA': {'Kebersihan & Rumah Tangga'}, 'ROKOK': {'Rokok'},
          'ES KRIM': {'Es Krim & Makanan Beku'}, 'PERMEN & COKELAT': {'Permen, Cokelat & Jeli'},
          'KEBUTUHAN BAYI': {'Kebutuhan Bayi'}}
_asal = dbar[asal_ada & (dbar.kategori != 'Belum Dikategorikan')]
_tak_dikenal = set(_asal.kategori_asal.str.upper()) - set(SETARA)
assert not _tak_dikenal, f'kategori DiaTa belum dipadankan: {_tak_dikenal}'
asal_beda = sum(k not in SETARA[a.upper()] for a, k in zip(_asal.kategori_asal, _asal.kategori))
kat = brg.groupby('kategori').agg(n=('id_barang', 'size'), omzet=('omzet_kumulatif', 'sum')).sort_values('omzet', ascending=False)
kat['pct'] = kat.omzet / kat.omzet.sum() * 100
KETEPATAN = 94   # hasil pemeriksaan manual dua sampel acak 100 barang (masing-masing 94 benar)

sep = sin[sin.tanggal.dt.strftime('%Y-%m') == '2026-09']


def ringkas(x):
    d = x.groupby('tanggal').size()
    return dict(nh=d.mean(), sd=d.std(), aov=x.total.mean(), med=x.total.median(),
                kecil=(x.total <= 10000).mean() * 100, margin=x.pendapatan.sum() / x.total.sum() * 100)


ra, rs = ringkas(t), ringkas(sep)
ks = stats.ks_2samp(t.total, sep.total)
bln = sin.assign(b=sin.tanggal.dt.strftime('%Y-%m')).groupby('b').total.sum()
y25, y26 = bln.loc['2025-01':'2025-09'].sum(), bln.loc['2026-01':'2026-09'].sum()
okt25 = bln.loc['2025-10']

# ------------------------------------------------------------------ dokumen
d = docx.Document(BASE)
set_cover(d, 'Milestone 3 - Design (Vinji Mart)', PROYEK, 'Milestone 3 - Design Kelompok 8 kelas BI B', tanggal=TANGGAL, lembar='A-3')
B = Builder(d)

B.h(2, '4.4 Design')
B.p('Tahap ini merancang arsitektur dan struktur Business Intelligence yang menjadi dasar implementasi ETL, data mart, dan dashboard Vinji Mart. '
    'Rancangan berangkat dari hasil Business Analysis pada Milestone 2, yaitu dua belas kebutuhan informasi, enam belas KPI, dan rancangan awal skema bintang dengan dua tabel fakta. '
    'Setiap rancangan pada dokumen ini langsung diwujudkan dalam berkas skrip dan SQL di repositori proyek, sehingga struktur yang dijelaskan sama dengan struktur yang dijalankan.')
B.p('Selama perancangan rinci, beberapa bagian rancangan awal disempurnakan. Penyempurnaan tersebut ditunjukkan pada Tabel 4.1.')
B.cap('Tabel 4.1 Penyempurnaan Rancangan dari Milestone 2')
B.table(['Bagian', 'Rancangan Milestone 2', 'Rancangan Milestone 3', 'Alasan'], [
    ['Dim_Tanggal', 'Atribut kalender dasar', 'Ditambah tanggal_ke, tahun_bulan, dan hari_besar', 'Sumbu grafik bulanan dan penjelasan pola Ramadan/Lebaran'],
    ['Dim_Barang', 'Kategori baku', 'Ditambah kategori_sumber dan kategori_asal', 'Melacak asal kategori (manual, aturan, belum) dan menyimpan kategori DiaTa untuk penelusuran'],
    ['Fact_Persediaan_Snapshot', 'Stok, nilai persediaan, margin, tiga flag', 'Ditambah omzet_kumulatif, umur_hari, dan flag_gudang_negatif', 'Dasar Pareto, aturan dead stock, dan KPI stok gudang negatif'],
    ['Fakta per barang per nota', 'Dievaluasi di Milestone 3', 'Tidak dibangun', 'Ekspor yang diperoleh hanya laporan per nota (lihat 4.4.2.2)'],
    ['Data penjualan bulan lampau', 'Data sintetis Januari 2025–September 2026', 'Generator dengan parameter tertulis dan laporan validasi', 'Dapat diulang dan diperiksa (lihat 4.4.3.3)'],
], [1700, 2000, 2400, 2206])

# 4.4.1
B.h(3, '4.4.1 Perancangan Arsitektur')
B.p('Arsitektur dirancang dalam dua sudut pandang. Arsitektur logikal menggambarkan hubungan antarkomponen tanpa memperhatikan teknologi, sedangkan arsitektur fisik menjelaskan teknologi yang dipakai untuk setiap komponen.')

B.h(4, '4.4.1.1 Arsitektur Logikal')
B.p('Arsitektur logikal Vinji Mart terdiri atas lima lapisan (Tabel 4.2 dan Gambar 4.1). Data mengalir dari sumber ke proses ETL, dibersihkan dan diintegrasikan, disimpan di data mart berbentuk skema bintang, lalu disajikan pada dashboard untuk pemilik toko.')
B.cap('Tabel 4.2 Arsitektur Logikal Data Mart Vinji Mart')
B.table(['Data Source', 'ETL Process', 'Preprocessing', 'Data Mart', 'Implementation'], [[
    'Laporan penjualan harian per nota\nData barang (master, harga, stok)\nData penjualan sintetis (bulan lampau)',
    'Extract: membaca berkas apa adanya\nTransform: menerapkan aturan bisnis dan membentuk dimensi serta fakta\nLoad: memuat ke data mart (muat ulang penuh)',
    'Data cleaning: format nota, nilai kosong, nota ganda\nNoise handling: stok negatif dan satuan keliru\nData integration: data asli dan sintetis dengan penanda sumber\nStandardisasi: kode, satuan, kategori',
    'Dua tabel fakta: penjualan per nota dan snapshot persediaan\nTiga dimensi: tanggal, kasir, barang',
    'Dashboard BI empat halaman\nPengambilan keputusan belanja ulang, obral, dan harga'
]], [1650, 1650, 1700, 1650, 1656], sz=18)
B.fig(FIG + '/m3_arsitektur_logikal.png', 'Gambar 4.1 Arsitektur Logikal BI Vinji Mart', width_cm=16)

B.h(4, '4.4.1.2 Arsitektur Fisik')
B.p('Arsitektur fisik menetapkan teknologi untuk setiap lapisan (Tabel 4.3 dan Gambar 4.2). Seluruh komponen memakai perangkat lunak gratis dan berjalan di laptop tim; Power BI Desktop dipakai secara lokal tanpa publikasi ke Power BI Service. '
    'Data mart PostgreSQL dijalankan di dalam container Docker agar lingkungan yang sama dapat dibuat ulang di laptop anggota lain dengan satu perintah.')
B.cap('Tabel 4.3 Arsitektur Fisik Data Mart Vinji Mart')
B.table(['Data Source', 'ETL Process', 'Preprocessing', 'Data Mart', 'Implementation'], [[
    'DiaTa Kasir (aplikasi kasir web): laporan penjualan harian dan data barang (.xls)\nBerkas CSV di data/raw/\nGenerator data/sintetis/',
    'Python 3.13: pandas, numpy, scipy\nextract.py, transform.py, kategori.py, load.py\nDijalankan oleh run_etl.py',
    'CSV staging di data/staging/ (5 tabel)\nlog_penolakan.csv\nAturan kategori dalam kategori_aturan.csv',
    'PostgreSQL 16 di Docker (port 5433)\nSkema mart: 3 dimensi, 2 fakta, 3 view\nDimuat dengan COPY (psycopg2)',
    'Power BI Desktop\nKonektor PostgreSQL, mode Import\nMeasure DAX'
]], [1650, 1650, 1700, 1650, 1656], sz=18)
B.fig(FIG + '/m3_arsitektur_fisik.png', 'Gambar 4.2 Arsitektur Fisik BI Vinji Mart', width_cm=16)
B.p('Versi perangkat lunak yang dipakai ditunjukkan pada Tabel 4.4. Daftar pustaka Python juga dicatat di berkas requirements.txt agar lingkungan dapat dipasang ulang.')
B.cap('Tabel 4.4 Komponen Perangkat Lunak')
B.table(['Komponen', 'Teknologi dan Versi', 'Fungsi'], [
    ['Sumber data', 'DiaTa Kasir (web)', 'Ekspor laporan penjualan harian dan data barang'],
    ['Bahasa ETL', 'Python 3.13; pandas 3.0, numpy 2.5, scipy 1.18', 'Ekstraksi, transformasi, data sintetis, uji statistik'],
    ['Konektor basis data', 'psycopg2 2.9', 'Memuat CSV staging ke PostgreSQL dengan COPY'],
    ['DBMS', 'PostgreSQL 16.16 (image postgres:16-alpine)', 'Data mart skema bintang'],
    ['Container', 'Docker Desktop 29.7, docker-compose.yml', 'Menjalankan PostgreSQL secara seragam'],
    ['Visualisasi', 'Power BI Desktop', 'Dashboard empat halaman'],
    ['Kontrol versi', 'Git 2.55 dan GitHub', 'Menyimpan kode, SQL, dan dataset'],
    ['Sistem operasi', 'Windows 11 64-bit', 'Lingkungan kerja tim'],
], [2000, 3300, 3006])

# 4.4.2
B.h(3, '4.4.2 Perancangan Data Warehouse / Data Mart')
B.p('Data mart dirancang dengan pendekatan dimensional modeling Ralph Kimball melalui empat langkah: memilih proses bisnis, menentukan grain, memilih dimensi, dan memilih fakta. '
    'Karena kebutuhan analisis hanya mencakup satu toko dengan dua proses bisnis, bentuk yang dipilih adalah data mart, bukan data warehouse perusahaan.')

B.h(4, '4.4.2.1 Pemilihan Proses')
B.p('Dua proses bisnis dipilih karena keduanya menjadi sumber seluruh KPI pada Milestone 2 (Tabel 4.5). Proses penjualan dicatat setiap kali kasir menyelesaikan transaksi, sedangkan proses persediaan tercermin pada posisi stok setiap barang ketika data barang diekspor.')
B.cap('Tabel 4.5 Proses Bisnis yang Dimodelkan')
B.table(['Proses Bisnis', 'Sumber Data', 'Pertanyaan yang Dijawab', 'KPI Terkait'], [
    ['Penjualan', f'Laporan penjualan harian DiaTa Kasir ({num(n_asli)} nota Oktober 2026) dan data sintetis ({num(n_sin)} nota)',
     'Berapa omzet, laba, dan jumlah nota? Kapan toko ramai? Bagaimana tren antarbulan?', 'Total Omzet, Laba Kotor, Margin, Jumlah Nota, AOV, Nota per Hari, Omzet per Minggu, Growth MoM'],
    ['Persediaan', f'Ekspor data barang 16 November 2026 ({num(len(dbar))} barang)',
     'Barang apa yang laris, tidak laku, atau hampir habis? Berapa modal di rak? Harga mana yang salah?', 'Pareto 80%, Nilai Persediaan, Days of Inventory, Dead Stock, Stok Kritis, Barang Margin ≤ 0, Kelengkapan Kategori, Stok Gudang Negatif'],
], [1400, 2300, 2500, 2106])
B.p('Hubungan proses bisnis dengan dimensi dirangkum dalam bus matrix pada Tabel 4.6. Dimensi tanggal dipakai bersama oleh kedua proses (conformed dimension), sehingga penjualan dan persediaan dapat dibandingkan pada sumbu waktu yang sama.')
B.cap('Tabel 4.6 Bus Matrix')
B.table(['Proses Bisnis', 'Dim_Tanggal', 'Dim_Kasir', 'Dim_Barang'], [
    ['Penjualan (Fact_Penjualan_Nota)', '✓ (tanggal nota)', '✓', '– (laporan tidak memuat barang per nota)'],
    ['Persediaan (Fact_Persediaan_Snapshot)', '✓ (tanggal snapshot)', '–', '✓'],
], [2800, 1700, 1100, 2706])

B.h(4, '4.4.2.2 Penentuan Grain Data')
B.cap('Tabel 4.7 Grain Tabel Fakta')
B.table(['Tabel Fakta', 'Grain', 'Jenis Fakta', 'Alasan'], [
    ['Fact_Penjualan_Nota', 'Satu nota penjualan', 'Transaction fact', 'Grain paling rinci yang tersedia pada laporan penjualan harian DiaTa Kasir'],
    ['Fact_Persediaan_Snapshot', 'Satu barang pada satu tanggal ekspor data barang', 'Periodic snapshot fact', 'Stok adalah posisi pada suatu saat; riwayat terbentuk setiap kali data barang diekspor'],
], [1900, 2000, 1500, 2906])
B.p('Milestone 2 menyatakan bahwa fakta dengan grain satu barang per nota akan dievaluasi bila DiaTa Kasir menyediakan laporan rinci. Ekspor yang diperoleh kelompok hanya laporan per nota (nomor nota, kasir, modal, total, dan pendapatan) tanpa daftar barang, sehingga fakta tersebut tidak dibangun. '
    'Akibatnya, analisis barang laris memakai kolom stok terjual kumulatif pada snapshot persediaan, bukan penjualan per barang per periode. Bila laporan rinci per barang tersedia di kemudian hari, fakta tersebut dapat ditambahkan dengan dimensi yang sama tanpa mengubah tabel yang sudah ada.')

B.h(4, '4.4.2.3 Pemilihan Tabel Dimensi')
B.cap('Tabel 4.8 Tabel Dimensi')
B.table(['Dimensi', 'Atribut Utama', 'Sumber', 'Baris', 'Perlakuan Perubahan'], [
    ['Dim_Tanggal', 'id_tanggal (yyyymmdd), tanggal, hari, nama_hari, minggu_ke, bulan, nama_bulan, kuartal, tahun, tahun_bulan, is_akhir_pekan, hari_besar',
     f'Dibangkitkan untuk {C.TANGGAL_AWAL[:4]}–{C.TANGGAL_AKHIR[:4]}', num(len(dtgl)), 'Tetap (tidak berubah)'],
    ['Dim_Kasir', 'id_kasir, peran', 'Kolom kasir laporan penjualan', '2', 'Tetap; dua akun kasir digabung menjadi peran Kasir'],
    ['Dim_Barang', 'id_barang, kode_barang, nama_barang, kategori, kategori_sumber, kategori_asal, satuan, tgl_terdaftar', 'Ekspor data barang', num(len(dbar)),
     'SCD Type 1: atribut diambil dari ekspor terbaru; harga dan stok disimpan di fakta snapshot sehingga riwayatnya tetap ada'],
], [1300, 3000, 1600, 700, 1706], sz=18)
B.p(f'Kategori bawaan DiaTa Kasir hanya terisi pada {num(asal_ada.sum())} barang ({pct(asal_ada.mean() * 100)}), dan {num(asal_beda)} di antaranya tidak sesuai dengan jenis barangnya, misalnya es krim Aice yang tercatat sebagai Roti, pena dan penghapus sebagai Rokok, serta parfum sebagai Minuman. '
    f'Karena itu kategori baru ditetapkan ulang untuk seluruh barang dengan aturan kata kunci (lihat 4.4.3.2). Daftar kategori baku beserta jumlah barang dan porsi omzet kumulatifnya ditunjukkan pada Tabel 4.9.')
B.cap('Tabel 4.9 Kategori Baku Dim_Barang')
B.table(['Kategori', 'Jumlah Barang', 'Porsi Omzet Kumulatif'],
        [[k, num(r.n), pct(r.pct)] for k, r in kat.iterrows()], [4000, 2000, 2306])

B.h(4, '4.4.2.4 Pemilihan Tabel Fakta')
B.p('Ukuran pada kedua tabel fakta beserta sifat agregasinya ditunjukkan pada Tabel 4.10. Sifat agregasi menentukan cara ukuran dijumlahkan pada dashboard: ukuran aditif boleh dijumlahkan ke semua dimensi, ukuran semi-aditif tidak boleh dijumlahkan antartanggal snapshot, dan ukuran non-aditif dihitung ulang dari komponennya.')
B.cap('Tabel 4.10 Ukuran pada Tabel Fakta')
B.table(['Tabel Fakta', 'Ukuran', 'Sifat', 'Keterangan'], [
    ['Fact_Penjualan_Nota', 'modal, total, laba_kotor', 'Aditif', 'laba_kotor = total − modal; nilai negatif (nota rugi) dipertahankan'],
    ['Fact_Penjualan_Nota', 'jumlah_nota', 'Aditif', 'Selalu 1; dijumlahkan menjadi jumlah nota'],
    ['Fact_Penjualan_Nota', 'no_nota, sumber_data', 'Degenerate / penanda', "Nomor nota tanpa tabel dimensi; 'asli' atau 'sintetis'"],
    ['Fact_Persediaan_Snapshot', 'stok_awal, stok_terjual, stok_sisa, stok_gudang, nilai_persediaan', 'Semi-aditif', 'Dijumlahkan antarbarang, tidak antartanggal snapshot'],
    ['Fact_Persediaan_Snapshot', 'omzet_kumulatif', 'Semi-aditif', 'harga_jual × stok_terjual sejak barang terdaftar; dasar Pareto'],
    ['Fact_Persediaan_Snapshot', 'harga_beli, harga_jual, margin_persen, umur_hari', 'Non-aditif', 'Ditampilkan per barang atau dirata-ratakan'],
    ['Fact_Persediaan_Snapshot', 'flag_dead_stock, flag_harga_salah, flag_stok_kritis, flag_gudang_negatif', 'Dihitung', 'Dijumlahkan sebagai banyaknya barang yang memenuhi aturan'],
], [1900, 2500, 1300, 2606])

B.h(4, '4.4.2.5 Struktur Fisik Data Warehouse / Data Mart')
B.p('Struktur fisik data mart ditunjukkan pada Gambar 4.3 dan Tabel 4.11. Seluruh tabel berada pada skema mart di PostgreSQL. Kunci tamu (foreign key) dan aturan CHECK dipasang di basis data sehingga data yang melanggar rancangan ditolak saat dimuat. '
    'Skrip DDL lengkap terdapat pada Lampiran A dan berkas sql/01_schema.sql.')
B.fig(FIG + '/m3_star_schema_fisik.png', 'Gambar 4.3 Struktur Fisik Star Schema Vinji Mart', width_cm=16)
B.cap('Tabel 4.11 Kunci dan Batasan Tabel')
B.table(['Tabel', 'Primary Key', 'Foreign Key', 'Batasan Lain', 'Baris'], [
    ['dim_tanggal', 'id_tanggal', '–', 'tanggal unik; hari 1–7; minggu_ke 1–5', num(len(dtgl))],
    ['dim_kasir', 'id_kasir', '–', 'peran unik', '2'],
    ['dim_barang', 'id_barang', '–', "kode_barang unik; kategori_sumber ∈ {manual, aturan, belum}", num(len(dbar))],
    ['fact_penjualan_nota', 'no_nota', 'id_tanggal, id_kasir', "laba_kotor = total − modal; sumber_data ∈ {asli, sintetis}; indeks pada id_tanggal", num(len(fpj))],
    ['fact_persediaan_snapshot', 'id_barang + id_tanggal_snapshot', 'id_barang, id_tanggal_snapshot', '–', num(len(fps))],
], [1900, 1700, 1700, 2200, 806])
B.p('Selain tabel, data mart memuat tiga view yang mempermudah dashboard dan pengujian (Tabel 4.12).')
B.cap('Tabel 4.12 View pada Data Mart')
B.table(['View', 'Isi', 'Dipakai untuk'], [
    ['v_penjualan_harian', 'Nota, omzet, modal, dan laba per tanggal dan sumber data', 'Tren harian dan pengujian'],
    ['v_penjualan_bulanan', 'Ringkasan per bulan dengan margin, AOV, Growth MoM, dan YoY', 'Grafik tren bulanan dan pengujian'],
    ['v_kpi_persediaan', 'Nilai persediaan, dead stock, stok kritis, harga salah, stok gudang negatif, kelengkapan kategori per snapshot', 'Kartu KPI persediaan dan pengujian'],
], [2100, 4100, 2106])

# 4.4.3
B.h(3, '4.4.3 ETL Design')
B.p('Proses ETL dirancang sebagai rangkaian skrip Python yang dijalankan dengan satu perintah (python etl/run_etl.py). Alurnya ditunjukkan pada Gambar 4.4 dan rinciannya pada Tabel 4.13. '
    'Hasil transformasi disimpan dulu sebagai CSV staging sebelum dimuat, sehingga setiap tabel dapat diperiksa sebelum masuk ke data mart. Pemuatan dilakukan dalam satu transaksi: bila satu langkah gagal, data mart lama tetap utuh.')
B.fig(FIG + '/m3_etl_design.png', 'Gambar 4.4 Rancangan Proses ETL Vinji Mart', width_cm=16)
B.cap('Tabel 4.13 Tahapan ETL')
B.table(['No', 'Tahap', 'Proses', 'Masukan', 'Keluaran'], [
    ['1', 'Extract', 'Membaca laporan penjualan asli, data sintetis, dan semua ekspor data barang sebagai teks; menambah penanda sumber_data; mengambil tanggal snapshot dari nama berkas', 'data/raw/*.csv, data/sintetis/*.csv', 'DataFrame mentah'],
    ['2a', 'Transform penjualan', 'Validasi format nota, tanggal dari enam digit awal nota, pencocokan dengan kolom tanggal, penolakan nilai kosong, pemetaan peran kasir, perhitungan laba kotor, penghapusan nota ganda', 'Penjualan mentah', 'fact_penjualan_nota'],
    ['2b', 'Transform barang', 'Perapian kode, akhiran kode ganda, baku satuan, kategori (manual → aturan → Belum Dikategorikan), ukuran turunan dan empat flag per snapshot', 'Data barang mentah', 'dim_barang, fact_persediaan_snapshot'],
    ['2c', 'Dimensi statis', 'Membangkitkan kalender 2025–2026 dan dua peran kasir', 'Parameter', 'dim_tanggal, dim_kasir'],
    ['3', 'Staging', 'Menulis lima tabel dan log penolakan', 'Hasil transform', 'data/staging/*.csv'],
    ['4', 'Load', 'Membuat ulang skema (01_schema.sql), COPY dimensi lalu fakta, membuat view (02_views.sql)', 'CSV staging', 'Skema mart PostgreSQL'],
    ['5', 'Uji', 'Menjalankan 24 query pengujian dan membandingkannya dengan nilai dari berkas sumber', 'Data mart, berkas sumber', 'docs/hasil_pengujian.csv'],
], [450, 1300, 3400, 1600, 1556], sz=18)

B.h(4, '4.4.3.1 Aturan Transformasi dan Penanganan Kualitas Data')
B.p('Masalah kualitas data yang ditemukan pada Milestone 2 ditangani dengan aturan pada Tabel 4.14. Prinsipnya, nilai yang meragukan tidak dihapus diam-diam: nilai tersebut dipertahankan dan diberi penanda, atau ditolak dan dicatat alasannya di log_penolakan.csv.')
B.cap('Tabel 4.14 Penanganan Masalah Kualitas Data')
B.table(['Masalah', 'Jumlah', 'Penanganan di ETL'], [
    ['Kode barang kosong atau hanya angka nol', '1 barang', 'Diganti kode TK + nomor urut (TK = tanpa kode)'],
    ['Kode barang ganda', f'{M["kode_dup"]} barang', 'Kode kedua diberi akhiran -2'],
    ['Satuan berupa angka', f'{num(M["satuan_angka"])} barang', 'Diganti PCS; isian "q" juga menjadi PCS, "1 kotak" menjadi KOTAK, "bundling" menjadi PAKET'],
    ['Kategori kosong', f'{num(M["kat_kosong"])} barang ({pct(M["kat_kosong_pct"])})', 'Ditetapkan dengan aturan kata kunci; sisanya Belum Dikategorikan'],
    ['Kategori bawaan tidak sesuai nama barang', f'{num(asal_beda)} dari {num(asal_ada.sum())} barang berkategori', 'Kategori ditetapkan ulang; kategori lama disimpan di kategori_asal'],
    ['Stok gudang negatif', f'{num(M["gudang_neg"])} barang', 'Dipertahankan; flag_gudang_negatif = true'],
    ['Stok sisa negatif', f'{num(M["sisa_neg"])} barang', 'Dipertahankan; nilai persediaan memakai max(stok_sisa, 0)'],
    ['Harga jual ≤ harga beli', f'{num(int((M["b"].harga_jual <= M["b"].harga_beli).sum()))} barang', 'Dipertahankan; flag_harga_salah = true'],
    ['Nota dengan laba negatif', f'{M["rugi"]} nota', 'Dipertahankan sebagai nota rugi'],
    ['Nota tidak valid (format, tanggal, nilai, peran, ganda)', '0 nota', 'Ditolak dan dicatat di log_penolakan.csv'],
], [2900, 1900, 3506])

B.h(4, '4.4.3.2 Standardisasi Kategori Barang')
B.p(f'Kategori ditetapkan dengan tiga lapis aturan. Pertama, koreksi manual per kode barang di berkas kategori_manual.csv ({len(manual)} barang saat ini). Kedua, {len(aturan)} baris aturan kata kunci di berkas kategori_aturan.csv yang dicocokkan berurutan: '
    'merek dan jenis barang yang spesifik dicek lebih dulu, baru kata umum seperti rasa atau satuan, agar misalnya susu rasa cokelat tidak tergolong permen. Ketiga, barang yang tidak cocok dengan aturan mana pun menjadi Belum Dikategorikan dan menunggu pemeriksaan manual.')
B.p(f'Dengan aturan tersebut, {pct(cak_brg)} barang memperoleh kategori, dan barang tersebut mencakup {pct(cak_omzet)} omzet kumulatif. Ketepatan aturan diperiksa secara manual pada dua sampel acak masing-masing 100 barang; pada kedua sampel, {KETEPATAN} barang berkategori benar. '
    f'Barang yang terbukti salah dimasukkan ke koreksi manual. Kelengkapan kategori ini menjadi nilai KPI Kelengkapan Kategori, yang naik dari baseline {pct(100 - M["kat_kosong_pct"])} pada Milestone 2.')

B.h(4, '4.4.3.3 Rancangan Data Sintetis')
B.p(f'Data asli yang tersedia hanya laporan penjualan Oktober 2026. Sesuai izin dosen, penjualan Januari 2025–September 2026 dibangkitkan oleh etl/generate_sintetis.py dengan mengikuti pola data Oktober. '
    'Parameter generator ditunjukkan pada Tabel 4.15. Data sintetis diberi nilai sumber_data = sintetis, sehingga dashboard dapat menampilkannya terpisah dan data ini dapat diganti ekspor asli tanpa mengubah rancangan.')
B.cap('Tabel 4.15 Parameter Generator Data Sintetis')
B.table(['Komponen', 'Aturan', 'Dasar'], [
    ['Jumlah nota per hari', f'Rata-rata Oktober ({num(ra["nh"], 1)} nota) × pola hari × pola minggu ke- × indeks volume × faktor hari besar, diacak dengan distribusi binomial negatif', 'Pola Oktober 2026, disusutkan 50% ke arah rata-rata agar tidak berlebihan'],
    ['Indeks volume bulanan', f'(jumlah jenis barang terdaftar s.d. akhir bulan ÷ jumlah s.d. Oktober 2026)^{num(C.ELASTISITAS_RAGAM, 1)}', 'Kolom tgl_masuk data barang; toko mulai mencatat barang Januari 2025'],
    ['Nilai nota dan margin', 'Diambil acak dari nota Oktober, disesuaikan inflasi 2,5% per tahun, dibulatkan ke Rp 500', 'Sebaran nilai nota dan margin Oktober'],
    ['Hari besar', 'Ramadan ×1,08; 7 hari jelang Lebaran ×1,20; Idulfitri hari ke-1 dan ke-2 tutup; 4 hari sesudahnya ×0,70; Iduladha dan Tahun Baru ×0,80', 'Asumsi kelompok; tanggal dari kalender pemerintah'],
    ['Kasir dan nomor nota', 'Porsi akun Admin dan kode akun mengikuti Oktober; nomor nota yymmdd + kode akun + nomor urut bulanan', 'Format nomor nota DiaTa Kasir'],
    ['Keterulangan', f'Seed acak tetap ({C.SEED})', 'Hasil sama setiap dijalankan'],
], [1700, 3900, 2706], sz=18)
B.p(f'Hasil generator divalidasi dengan membandingkan September 2026 (sintetis) dan Oktober 2026 (asli), seperti ditunjukkan pada Tabel 4.16. Sebaran nilai nota keduanya tidak berbeda nyata menurut uji Kolmogorov-Smirnov (D = {num(ks.statistic, 3)}; p = {num(ks.pvalue, 3)}). '
    f'Data sintetis berisi {num(n_sin)} nota. Omzet Januari–September 2026 lebih tinggi {pct((y26 / y25 - 1) * 100)} dibanding periode yang sama tahun 2025, sesuai dengan bertambahnya jenis barang toko (Gambar 4.5).')
B.cap('Tabel 4.16 Validasi Data Sintetis')
B.table(['Ukuran', 'Oktober 2026 (asli)', 'September 2026 (sintetis)'], [
    ['Nota per hari (rata-rata)', num(ra['nh'], 1), num(rs['nh'], 1)],
    ['Nota per hari (simpangan baku)', num(ra['sd'], 1), num(rs['sd'], 1)],
    ['Nilai nota rata-rata', rp(ra['aov']), rp(rs['aov'])],
    ['Nilai nota median', rp(ra['med']), rp(rs['med'])],
    ['Nota ≤ Rp 10.000', pct(ra['kecil']), pct(rs['kecil'])],
    ['Margin kotor', pct(ra['margin']), pct(rs['margin'])],
], [3300, 2500, 2506])
B.fig(FIG + '/m3_omzet_bulanan.png', 'Gambar 4.5 Omzet Bulanan Data Sintetis dan Data Asli', width_cm=16)
B.p('Data sintetis hanya dipakai untuk menunjukkan kemampuan analisis tren MoM dan YoY. Kesimpulan bisnis tentang tren tetap memerlukan ekspor laporan bulan sebelumnya dari DiaTa Kasir.')

B.h(4, '4.4.3.4 Jadwal dan Mekanisme Pembaruan')
B.p('Sesuai prosedur pada Milestone 1 dan 2 (ekspor ±15 menit per minggu), data mart diperbarui setiap minggu dengan langkah berikut.')
B.ol([
    'Admin mengekspor laporan penjualan minggu sebelumnya dan data barang terbaru dari DiaTa Kasir, lalu menyimpannya di folder data/raw dengan periode atau tanggal ekspor pada nama berkas.',
    'Tim menjalankan python etl/run_etl.py. Semua ekspor penjualan dibaca, dan data sintetis pada bulan yang sudah memiliki ekspor asli otomatis diganti oleh data asli. Ekspor data barang yang baru menambah satu snapshot persediaan, sedangkan atribut barang diperbarui dari ekspor terbaru.',
    'Tim menjalankan python etl/uji_data.py dan memeriksa log_penolakan.csv. Data mart dipakai hanya bila semua pengujian sesuai.',
    'Pemilik menekan Refresh di Power BI Desktop untuk memuat data terbaru.',
])
B.p('Laporan penjualan Oktober 2026 diperoleh dalam bentuk cetakan PDF tanpa lapisan teks, sehingga isinya diekstrak sekali menjadi CSV di luar ETL rutin, lalu dicocokkan dengan baris TOTAL laporan (1.507 nota; total Rp 25.117.600). '
    'Untuk pembaruan rutin, laporan sebaiknya diekspor dalam bentuk tabel agar langkah ekstraksi tersebut tidak diperlukan.')

# 4.4.4
B.h(3, '4.4.4 Rancangan Dashboard')
B.p('Rancangan dashboard menurunkan kebutuhan informasi pada Tabel 8 Milestone 2 menjadi halaman, visual, measure DAX, dan filter (Tabel 4.17). Tabel dim_tanggal ditandai sebagai tabel tanggal di Power BI agar fungsi waktu seperti DATEADD dan SAMEPERIODLASTYEAR dapat dipakai.')
B.cap('Tabel 4.17 Rancangan Halaman Dashboard')
B.table(['Halaman', 'Visual', 'Measure Utama', 'Filter / Slicer'], [
    ['Ringkasan Penjualan', 'Kartu KPI; grafik garis omzet bulanan; kolom nota per hari dan per minggu ke-; histogram nilai nota',
     'Total Omzet, Laba Kotor, Margin %, Jumlah Nota, AOV, Growth MoM, Growth YoY', 'Tahun-bulan, sumber data, peran'],
    ['Produk dan Kategori', 'Batang 10 barang teratas; diagram Pareto; treemap kategori', 'Omzet Kumulatif, % Kumulatif, Jumlah Barang Pareto 80%', 'Kategori'],
    ['Persediaan', 'Kartu KPI; tabel dead stock dan stok kritis', 'Nilai Persediaan, Days of Inventory, Jumlah dan Modal Dead Stock, Jumlah Stok Kritis', 'Kategori, tanggal snapshot'],
    ['Kontrol Harga dan Kualitas Data', 'Tabel barang margin ≤ 0; gauge kelengkapan kategori; kartu stok gudang negatif', 'Barang Margin ≤ 0, Kelengkapan Kategori %, Stok Gudang Negatif', 'Kategori, sumber kategori'],
], [1700, 2600, 2400, 1606], sz=18)

# Lampiran
B.h(2, 'LAMPIRAN')
B.h(3, 'Lampiran A. Skrip DDL Data Mart (sql/01_schema.sql)')
B.code((C.SQL / '01_schema.sql').read_text(encoding='utf-8'))
B.h(3, 'Lampiran B. Struktur Repositori Proyek')
B.p('Seluruh berkas proyek tersimpan di repositori https://github.com/samythh/tb-bi-vinji-mart dengan struktur berikut.', indent=False)
B.code('''tb-bi-vinji-mart/
├── data/
│   ├── raw/            ekspor DiaTa Kasir (penjualan Oktober 2026, data barang)
│   ├── sintetis/       penjualan sintetis Jan 2025–Sep 2026 dan laporan validasi
│   └── staging/        hasil transform: 3 dimensi, 2 fakta, log penolakan
├── etl/
│   ├── config.py           lokasi berkas, koneksi basis data, parameter
│   ├── generate_sintetis.py
│   ├── extract.py, transform.py, kategori.py, load.py
│   ├── run_etl.py          menjalankan seluruh tahap ETL
│   ├── uji_data.py         pengujian data mart terhadap berkas sumber
│   └── kategori_aturan.csv, kategori_manual.csv
├── sql/                01_schema.sql, 02_views.sql, 03_pengujian.sql
├── docs/               dokumen milestone dan hasil pengujian
├── scripts/            pembangun dokumen dan gambar
├── docker-compose.yml  PostgreSQL 16 (port 5433)
└── requirements.txt''')

baris_utuh(d)
finalize(d)
d.save(OUT)
print('saved', OUT)
