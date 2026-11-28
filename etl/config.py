"""Konfigurasi bersama untuk generator data sintetis, ETL, dan pengujian."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / 'data' / 'raw'
SINTETIS = ROOT / 'data' / 'sintetis'
STAGING = ROOT / 'data' / 'staging'
SQL = ROOT / 'sql'

# ---- sumber data asli (ekspor DiaTa Kasir)
FILE_PENJUALAN_ASLI = RAW / 'penjualan_vinjimart_okt2026.csv'   # acuan pola data sintetis dan baseline
POLA_PENJUALAN = 'penjualan_vinjimart_*.csv'                    # semua ekspor penjualan asli
FILE_BARANG = RAW / 'master_barang_vinjimart_2026-11-16.csv'   # ekspor terbaru (dipakai generator dan baseline)
POLA_BARANG = 'master_barang_vinjimart_*.csv'                  # setiap file = satu snapshot; tanggal dari nama file
FILE_PENJUALAN_SINTETIS = SINTETIS / 'penjualan_sintetis_2025-01_2026-09.csv'

# ---- koneksi data mart PostgreSQL (lihat docker-compose.yml; kata sandi hanya untuk lokal)
DB = {
    'host': os.environ.get('VINJI_DB_HOST', 'localhost'),
    'port': int(os.environ.get('VINJI_DB_PORT', 5433)),
    'dbname': os.environ.get('VINJI_DB_NAME', 'vinjimart'),
    'user': os.environ.get('VINJI_DB_USER', 'bi'),
    'password': os.environ.get('VINJI_DB_PASSWORD', 'bi_vinjimart'),
}
SCHEMA = 'mart'

# ---- rentang minimum Dim_Tanggal. ETL memperluasnya otomatis sampai 1 Januari tahun data
# pertama dan 31 Desember tahun data terakhir, sehingga ekspor baru tidak pernah kehilangan tanggal.
TANGGAL_AWAL = '2025-01-01'
TANGGAL_AKHIR = '2026-12-31'

# ---- aturan analisis (sama dengan definisi KPI di Milestone 2)
DEAD_STOCK_HARI = 90          # terjual 0 dan terdaftar >= 90 hari
KRITIS_KUANTIL = 0.8          # 20% barang terlaris (stok_terjual >= kuantil 0,8)
KRITIS_STOK_MAKS = 2          # ... dengan stok sisa <= 2

# ---- parameter data sintetis (asumsi; dijelaskan di Milestone 3)
SEED = 2026
SINTETIS_MULAI = '2025-01-01'
SINTETIS_SELESAI = '2026-09-30'
ELASTISITAS_RAGAM = 0.5       # jumlah nota ~ (jumlah jenis barang terdaftar)^0,5
INFLASI_TAHUNAN = 0.025       # harga 2,5% per tahun lebih rendah sebelum Oktober 2026
PENYUSUTAN_POLA = 0.5         # pola hari/minggu Oktober disusutkan 50% ke arah rata-rata
NB_DISPERSI = 100             # dispersi binomial negatif jumlah nota harian

# Hari besar (tanggal pemerintah). Faktor dikalikan ke rata-rata jumlah nota harian.
HARI_BESAR = {
    'ramadan': [('2025-03-01', '2025-03-30'), ('2026-02-19', '2026-03-19')],
    'idulfitri': ['2025-03-31', '2026-03-20'],
    'iduladha': ['2025-06-06', '2026-05-27'],
    'tahun_baru': ['2025-01-01', '2026-01-01'],
}
FAKTOR = {
    'ramadan': 1.08,          # takjil dan kebutuhan berbuka
    'jelang_lebaran': 1.20,   # 7 hari terakhir sebelum Idulfitri
    'idulfitri_tutup': 0.0,   # toko tutup hari ke-1 dan ke-2 Idulfitri
    'pasca_lebaran': 0.70,    # 4 hari setelah toko buka kembali
    'iduladha': 0.80,
    'tahun_baru': 0.80,
}
