"""Gambar untuk Milestone 3: arsitektur logikal, arsitektur fisik, star schema fisik, ETL design."""
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = sys.argv[1]
plt.rcParams['font.family'] = 'Times New Roman'

BIRU, HIJAU, KUNING, UNGU, ABU = '#e8f0fb', '#eaf6ec', '#fdf3e3', '#f3eaf8', '#f2f2f2'
FAKTA, DIM = '#fde9d9', '#e8f0fb'


def box(ax, x, y, w, h, title, lines=(), fc='#ffffff', ec='#333333', tsize=10, lsize=8.5, align='center'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.08', fc=fc, ec=ec, lw=1.1))
    if lines:
        ax.text(x + w / 2, y + h - 0.2, title, ha='center', va='top', fontsize=tsize, weight='bold')
        tx = x + w / 2 if align == 'center' else x + 0.2
        ax.text(tx, y + h - 0.62, '\n'.join(lines), ha=align, va='top', fontsize=lsize, linespacing=1.4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha='center', va='center', fontsize=tsize, weight='bold', linespacing=1.3)


def arrow(ax, x1, y1, x2, y2, label=None, style='-|>'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle=style, lw=1.1, color='#333333'))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.15, label, ha='center', va='bottom', fontsize=7.5, style='italic')


def lajur(ax, xs, judul, warna, y0=0.2, h=6.8, w=3.6):
    for x, t, c in zip(xs, judul, warna):
        ax.add_patch(FancyBboxPatch((x, y0), w, h, boxstyle='round,pad=0.02,rounding_size=0.1', fc=c, ec='none'))
        ax.text(x + w / 2, y0 + h - 0.25, t, ha='center', va='top', fontsize=10.5, weight='bold')


# 1. Arsitektur logikal ------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 3.9))
ax.set_xlim(0, 20.2); ax.set_ylim(0, 7.2); ax.axis('off')
xs = [0.1, 4.1, 8.1, 12.1, 16.1]
lajur(ax, xs, ['Data Source', 'ETL Process', 'Preprocessing', 'Data Mart', 'Implementation'], [BIRU, HIJAU, HIJAU, KUNING, UNGU])
box(ax, 0.4, 4.1, 3.0, 1.8, 'Laporan penjualan\nper nota', tsize=9)
box(ax, 0.4, 1.9, 3.0, 1.8, 'Data barang\n(master + stok)', tsize=9)
box(ax, 0.4, 0.45, 3.0, 1.1, 'Data sintetis\n(bulan lampau)', tsize=8.5, fc='#ffffff', ec='#888888')
box(ax, 4.4, 4.6, 3.0, 1.3, 'Extract', tsize=9.5)
box(ax, 4.4, 2.8, 3.0, 1.3, 'Transform', tsize=9.5)
box(ax, 4.4, 1.0, 3.0, 1.3, 'Load', tsize=9.5)
box(ax, 8.4, 1.0, 3.0, 4.9, 'Pembersihan\n& integrasi', ['', 'validasi format', 'penanganan nilai', 'negatif/ganda', 'standardisasi kode,', 'satuan, kategori', 'penurunan ukuran', 'dan penanda', 'staging'], tsize=9, lsize=8.3)
box(ax, 12.4, 3.6, 3.0, 2.3, 'Fakta', ['Penjualan Nota', 'Persediaan Snapshot'], fc='#ffffff', tsize=9.5, lsize=8.5)
box(ax, 12.4, 1.0, 3.0, 2.3, 'Dimensi', ['Tanggal, Kasir,', 'Barang'], fc='#ffffff', tsize=9.5, lsize=8.5)
box(ax, 16.4, 3.6, 3.0, 2.3, 'Dashboard BI', ['4 halaman,', 'KPI, slicer'], tsize=9.5, lsize=8.5)
box(ax, 16.4, 1.0, 3.0, 2.3, 'Pengambilan\nkeputusan', tsize=9)
for y in (5.0, 2.8):
    arrow(ax, 3.4, y, 4.4, 5.25 if y == 5.0 else 3.45)
arrow(ax, 3.4, 1.0, 4.4, 3.2)
arrow(ax, 5.9, 4.6, 5.9, 4.1); arrow(ax, 5.9, 2.8, 5.9, 2.3)
arrow(ax, 7.4, 3.45, 8.4, 3.45)
arrow(ax, 11.4, 1.65, 12.4, 2.1); arrow(ax, 11.4, 1.65, 12.4, 4.5)
arrow(ax, 15.4, 4.75, 16.4, 4.75); arrow(ax, 15.4, 2.15, 16.4, 4.2)
arrow(ax, 17.9, 3.6, 17.9, 3.3)
fig.savefig(OUT + '/m3_arsitektur_logikal.png', dpi=200, bbox_inches='tight'); plt.close(fig)

# 2. Arsitektur fisik ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 4.6))
ax.set_xlim(0, 20.2); ax.set_ylim(0, 8.6); ax.axis('off')
lajur(ax, xs, ['Data Source', 'ETL Process', 'Preprocessing', 'Data Mart', 'Implementation'], [BIRU, HIJAU, HIJAU, KUNING, UNGU], y0=1.3, h=7.1)
box(ax, 0.35, 5.7, 3.1, 2.1, 'DiaTa Kasir (web)', ['Laporan Penjualan Harian', 'Data Barang (.xls)'], tsize=9, lsize=8.2)
box(ax, 0.35, 3.4, 3.1, 1.8, 'data/raw/', ['2 file CSV hasil ekspor'], tsize=9, lsize=8.2)
box(ax, 0.35, 1.55, 3.1, 1.5, 'data/sintetis/', ['generate_sintetis.py'], tsize=9, lsize=8.2, ec='#888888')
box(ax, 4.35, 1.55, 3.1, 6.25, 'Python 3.13', ['pandas, numpy, scipy', '', 'extract.py', 'transform.py', 'kategori.py', '', 'run_etl.py', '(menjalankan', 'semua tahap)'], tsize=9.5, lsize=8.2)
box(ax, 8.35, 4.3, 3.1, 3.5, 'data/staging/', ['5 file CSV', '(3 dimensi, 2 fakta)', '', 'log_penolakan.csv'], tsize=9, lsize=8.2)
box(ax, 8.35, 1.55, 3.1, 2.3, 'load.py', ['psycopg2', 'COPY ke PostgreSQL'], tsize=9, lsize=8.2)
box(ax, 12.35, 1.55, 3.1, 6.25, 'PostgreSQL 16', ['Docker container', 'vinjimart_db, port 5433', '', 'skema mart:', '3 dimensi, 2 fakta,', '3 view', '', 'sql/01_schema.sql', 'sql/02_views.sql', 'sql/03_pengujian.sql'], tsize=9.5, lsize=8.2)
box(ax, 16.35, 4.3, 3.1, 3.5, 'Power BI Desktop', ['konektor PostgreSQL', '(mode Import)', 'measure DAX', '4 halaman'], tsize=9.5, lsize=8.2)
box(ax, 16.35, 1.55, 3.1, 2.3, 'Pengguna', ['Pemilik toko'], tsize=9.5, lsize=8.2)
arrow(ax, 1.9, 5.7, 1.9, 5.2, None)
ax.text(2.05, 5.42, 'ekspor', fontsize=7.5, style='italic', va='center')
arrow(ax, 3.45, 4.3, 4.35, 4.9); arrow(ax, 3.45, 2.3, 4.35, 3.2)
arrow(ax, 7.45, 6.05, 8.35, 6.05, 'transform')
arrow(ax, 9.9, 4.3, 9.9, 3.85)
arrow(ax, 11.45, 2.7, 12.35, 2.7, 'COPY')
arrow(ax, 15.45, 6.05, 16.35, 6.05, 'refresh'); arrow(ax, 17.9, 4.3, 17.9, 3.85)
ax.add_patch(FancyBboxPatch((0.1, 0.1), 19.6, 0.85, boxstyle='round,pad=0.02,rounding_size=0.1', fc=ABU, ec='none'))
ax.text(9.9, 0.52, 'Lingkungan: laptop Windows 11 64-bit (RAM minimal 8 GB)  |  Docker Desktop  |  Git + GitHub (kode dan dataset)  |  Google Drive (lampiran proyek)',
        ha='center', va='center', fontsize=8.6)
fig.savefig(OUT + '/m3_arsitektur_fisik.png', dpi=200, bbox_inches='tight'); plt.close(fig)

# 3. Star schema fisik -------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 7.4))
ax.set_xlim(0, 22); ax.set_ylim(0, 14.8); ax.axis('off')
L = 'left'
box(ax, 7.7, 8.2, 6.6, 6.4, 'dim_tanggal', ['PK id_tanggal  INTEGER', '     tanggal  DATE', '     hari  SMALLINT', '     nama_hari  VARCHAR(10)', '     tanggal_ke, minggu_ke  SMALLINT',
                                             '     bulan, kuartal, tahun  SMALLINT', '     nama_bulan  VARCHAR(10)', '     tahun_bulan  CHAR(7)', '     is_akhir_pekan  BOOLEAN', '     hari_besar  VARCHAR(20)'], fc=DIM, align=L, lsize=8.6)
box(ax, 0.2, 0.6, 6.6, 2.0, 'dim_kasir', ['PK id_kasir  SMALLINT', '     peran  VARCHAR(10)'], fc=DIM, align=L, lsize=8.6)
box(ax, 7.7, 0.6, 6.6, 4.9, 'dim_barang', ['PK id_barang  INTEGER', '     kode_barang  VARCHAR(40)', '     nama_barang  VARCHAR(150)', '     kategori  VARCHAR(40)', '     kategori_sumber  VARCHAR(10)',
                                             '     kategori_asal  VARCHAR(40)', '     satuan  VARCHAR(10)', '     tgl_terdaftar  DATE'], fc=DIM, align=L, lsize=8.6)
box(ax, 0.2, 6.0, 6.6, 5.0, 'fact_penjualan_nota', ['PK no_nota  VARCHAR(11)', 'FK id_tanggal  INTEGER', 'FK id_kasir  SMALLINT', '     modal  BIGINT', '     total  BIGINT',
                                                    '     laba_kotor  BIGINT', '     jumlah_nota  SMALLINT', '     sumber_data  VARCHAR(8)'], fc=FAKTA, align=L, lsize=8.6)
box(ax, 15.2, 4.6, 6.6, 6.6, 'fact_persediaan_snapshot', ['PK,FK id_barang  INTEGER', 'PK,FK id_tanggal_snapshot  INTEGER', '     harga_beli, harga_jual  BIGINT', '     stok_awal, stok_terjual  INTEGER',
                                                         '     stok_sisa, stok_gudang  INTEGER', '     nilai_persediaan  BIGINT', '     omzet_kumulatif  BIGINT', '     margin_persen  NUMERIC(7,2)',
                                                         '     umur_hari  INTEGER', '     flag_dead_stock, flag_harga_salah,', '     flag_stok_kritis, flag_gudang_negatif', '     BOOLEAN'], fc=FAKTA, align=L, lsize=8.6)
arrow(ax, 6.8, 9.8, 7.7, 9.8, 'N : 1')
arrow(ax, 3.5, 6.0, 3.5, 2.6)
ax.text(3.7, 4.3, 'N : 1', fontsize=7.5, style='italic', va='center')
arrow(ax, 15.2, 9.8, 14.3, 9.8, 'N : 1')
arrow(ax, 15.2, 5.0, 14.3, 5.0, 'N : 1')
ax.text(18.5, 2.3, 'Keterangan\nPK = primary key\nFK = foreign key\nOranye = tabel fakta\nBiru = tabel dimensi\nPanah menunjuk tabel induk', fontsize=8.6, va='center', ha='center',
        bbox=dict(boxstyle='round', fc='#ffffff', ec='#999999'))
fig.savefig(OUT + '/m3_star_schema_fisik.png', dpi=200, bbox_inches='tight'); plt.close(fig)

# 4. ETL design --------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11, 5.6))
ax.set_xlim(0, 22); ax.set_ylim(0, 11.2); ax.axis('off')
box(ax, 0.2, 8.4, 3.6, 2.4, 'Sumber', ['penjualan_*.csv', '(asli, Okt 2026)'], fc=BIRU, lsize=8.2)
box(ax, 0.2, 5.4, 3.6, 2.4, 'Sumber', ['master_barang_', '2026-11-16.csv'], fc=BIRU, lsize=8.2)
box(ax, 0.2, 2.4, 3.6, 2.4, 'Generator', ['penjualan_sintetis', 'Jan 2025-Sep 2026'], fc='#ffffff', lsize=8.2)
box(ax, 4.6, 5.4, 3.4, 5.4, '1. Extract', ['baca CSV', 'sebagai teks', '', 'tambah', 'sumber_data', '', 'tanggal snapshot', 'dari nama file'], fc=HIJAU, lsize=8.2)
box(ax, 8.8, 5.9, 5.0, 4.9, '2a. Transform penjualan', ['validasi format nota', 'tanggal = 6 digit awal nota', 'cek tanggal vs kolom tanggal', 'tolak modal/total kosong', 'peran: Kasir / Admin',
                                                       'laba_kotor = total - modal', 'buang nota ganda'], fc=HIJAU, lsize=8.2)
box(ax, 8.8, 0.3, 5.0, 5.1, '2b. Transform barang', ['kode dirapikan; kosong -> TK',
                                                    'kode ganda diberi akhiran', 'satuan angka -> PCS', 'kategori: manual -> aturan', '-> Belum Dikategorikan', 'ukuran turunan dan 4 flag',
                                                    'dim_tanggal 2025-2026'], fc=HIJAU, lsize=8.2)
box(ax, 14.6, 5.9, 3.4, 4.9, '3. Staging', ['5 CSV', 'dimensi + fakta', '', 'log_penolakan', '.csv'], fc=KUNING, lsize=8.2)
box(ax, 14.6, 0.3, 3.4, 5.1, '4. Load', ['01_schema.sql', '(buat ulang)', 'COPY dimensi', 'COPY fakta', '02_views.sql', 'satu transaksi'], fc=KUNING, lsize=8.2)
box(ax, 18.8, 5.9, 3.0, 4.9, '5. Uji', ['uji_data.py', '24 query', 'vs sumber'], fc=UNGU, lsize=8.2)
box(ax, 18.8, 0.3, 3.0, 5.1, '6. Power BI', ['Refresh', '(Import)', '4 halaman', 'dashboard'], fc=UNGU, lsize=8.2)
arrow(ax, 3.8, 9.6, 4.6, 9.0); arrow(ax, 3.8, 6.6, 4.6, 6.6); arrow(ax, 3.8, 3.6, 4.6, 5.9)
arrow(ax, 8.0, 8.8, 8.8, 8.8); arrow(ax, 8.0, 6.0, 8.8, 3.6)
arrow(ax, 13.8, 8.4, 14.6, 8.4); arrow(ax, 13.8, 3.6, 14.6, 7.2)
arrow(ax, 16.3, 5.9, 16.3, 5.4); arrow(ax, 18.0, 3.0, 18.8, 3.0); arrow(ax, 18.0, 4.6, 18.8, 7.6)
fig.savefig(OUT + '/m3_etl_design.png', dpi=200, bbox_inches='tight'); plt.close(fig)

# 5. Omzet bulanan: data sintetis vs data asli (dari staging) -----------------------
import pandas as pd
from pathlib import Path
ST = Path(__file__).resolve().parent.parent / 'data' / 'staging'
f = pd.read_csv(ST / 'fact_penjualan_nota.csv')
t = pd.read_csv(ST / 'dim_tanggal.csv')
m = f.merge(t[['id_tanggal', 'tahun_bulan']], on='id_tanggal').groupby(['tahun_bulan', 'sumber_data']).total.sum().reset_index()
fig, ax = plt.subplots(figsize=(10, 3.4))
warna = {'sintetis': '#9db8d9', 'asli': '#d9822b'}
x = range(len(m))
ax.bar(x, m.total / 1e6, color=[warna[s] for s in m.sumber_data], width=0.75)
ax.set_xticks(list(x)); ax.set_xticklabels([s[2:4] + '/' + s[5:] for s in m.tahun_bulan], fontsize=8, rotation=0)
ax.set_ylabel('Omzet (juta Rp)', fontsize=9); ax.tick_params(axis='y', labelsize=8)
for s in ['top', 'right']:
    ax.spines[s].set_visible(False)
ax.grid(axis='y', color='#dddddd', lw=0.6); ax.set_axisbelow(True)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=warna['sintetis'], label='Sintetis (Jan 2025 - Sep 2026)'), Patch(color=warna['asli'], label='Asli (Okt 2026)')],
          fontsize=8, frameon=False, loc='upper left')
for i, r in m.iterrows():
    if r.tahun_bulan in ('2025-03', '2026-03'):
        ax.annotate('Ramadan/\nLebaran', (i, r.total / 1e6), xytext=(0, 4), textcoords='offset points', ha='center', fontsize=7)
ax.set_xlabel('Bulan (yy/mm)', fontsize=9)
fig.savefig(OUT + '/m3_omzet_bulanan.png', dpi=200, bbox_inches='tight'); plt.close(fig)
print('ok')
