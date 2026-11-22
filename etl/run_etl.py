"""Menjalankan seluruh pipeline ETL Vinji Mart.

    python etl/run_etl.py              # extract -> transform -> staging CSV -> load PostgreSQL
    python etl/run_etl.py --tanpa-load # hanya sampai staging CSV

Data sintetis dibangkitkan terpisah dengan etl/generate_sintetis.py.
"""
import argparse
import time

import config as C
import extract
import load
import transform


def tulis_staging(tabel, log):
    C.STAGING.mkdir(parents=True, exist_ok=True)
    for nama, df in tabel.items():
        out = df.copy()
        for c in out.columns:
            if str(out[c].dtype).startswith('datetime'):
                out[c] = out[c].dt.strftime('%Y-%m-%d')
            elif out[c].dtype == bool:
                out[c] = out[c].map({True: 'true', False: 'false'})
        out.to_csv(C.STAGING / f'{nama}.csv', index=False, encoding='utf-8')
    log.to_csv(C.STAGING / 'log_penolakan.csv', index=False, encoding='utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tanpa-load', action='store_true')
    args = ap.parse_args()
    t0 = time.time()

    print('[1/4] Extract')
    raw_p, diganti = extract.penjualan()
    snap = extract.barang()
    print(f'      penjualan: {len(raw_p):,} baris ({(raw_p.sumber_data == "asli").sum():,} asli; '
          f'{diganti:,} nota sintetis diganti data asli); barang: '
          + ', '.join(f'{len(b):,} baris (snapshot {t:%d-%m-%Y})' for t, b in snap))

    print('[2/4] Transform')
    tabel, log, info = transform.jalankan(raw_p, snap)
    for k, v in tabel.items():
        print(f'      {k:26} {len(v):>7,} baris')
    db = tabel['dim_barang']
    print(f'      ditolak: {info["ditolak"]}; laba tidak cocok dengan kolom pendapatan: {info["selisih_pendapatan"]}; '
          f'kode kosong diganti: {info["kode_tanpa"]}; kode ganda diberi akhiran: {info["kode_ganda"]}')
    print(f'      kategori terisi: {(db.kategori_sumber != "belum").mean() * 100:.1f}% '
          f'({(db.kategori_sumber == "manual").sum()} manual, {(db.kategori_sumber == "aturan").sum()} aturan)')

    print('[3/4] Staging CSV ->', C.STAGING.relative_to(C.ROOT))
    tulis_staging(tabel, log)

    if args.tanpa_load:
        print('[4/4] Load dilewati (--tanpa-load)')
    else:
        print(f'[4/4] Load -> PostgreSQL {C.DB["host"]}:{C.DB["port"]}/{C.DB["dbname"]} skema {C.SCHEMA}')
        for k, v in load.muat().items():
            print(f'      {k:26} {v:>7,} baris')
    print(f'Selesai dalam {time.time() - t0:.1f} detik')


if __name__ == '__main__':
    main()
