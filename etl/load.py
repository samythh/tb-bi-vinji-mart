"""Load: memuat CSV staging ke data mart PostgreSQL (full refresh).

Urutan: buat ulang skema (sql/01_schema.sql) -> COPY dimensi -> COPY fakta -> buat view
(sql/02_views.sql). Semua langkah berjalan dalam satu transaksi; bila satu langkah gagal,
data mart lama tetap utuh.
"""
import psycopg2

import config as C

URUTAN = ['dim_tanggal', 'dim_kasir', 'dim_barang', 'fact_penjualan_nota', 'fact_persediaan_snapshot']


def koneksi():
    return psycopg2.connect(**C.DB)


def muat(staging_dir=C.STAGING):
    with koneksi() as conn, conn.cursor() as cur:
        cur.execute((C.SQL / '01_schema.sql').read_text(encoding='utf-8'))
        jumlah = {}
        for tabel in URUTAN:
            f = staging_dir / f'{tabel}.csv'
            with open(f, encoding='utf-8') as fh:
                kolom = fh.readline().strip()
                cur.copy_expert(f"COPY {C.SCHEMA}.{tabel} ({kolom}) FROM STDIN WITH (FORMAT csv, NULL '')", fh)
            cur.execute(f'SELECT COUNT(*) FROM {C.SCHEMA}.{tabel}')
            jumlah[tabel] = cur.fetchone()[0]
        cur.execute((C.SQL / '02_views.sql').read_text(encoding='utf-8'))
    conn.close()
    return jumlah
