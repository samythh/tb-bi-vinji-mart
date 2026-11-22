"""Pengujian data mart: hasil query PostgreSQL dibandingkan dengan file sumber.

Nilai harapan dihitung langsung dari CSV mentah (data/raw dan data/sintetis) tanpa melalui
ETL, sebagian memakai perhitungan baseline Milestone 2 (scripts/metrics.py). Hasil ditulis
ke docs/hasil_pengujian.csv.

    python etl/uji_data.py
"""
import re
import sys

import pandas as pd

import config as C
import load

sys.path.insert(0, str(C.ROOT / 'scripts'))
from metrics import M  # noqa: E402  (baseline Milestone 2 dari data mentah)


def harapan():
    t, b = M['t'], M['b']
    s = pd.read_csv(C.FILE_PENJUALAN_SINTETIS, encoding='utf-8-sig', parse_dates=['tanggal'])
    # bulan yang sudah memiliki ekspor asli tidak memakai data sintetis
    bulan_asli = set(pd.concat([pd.read_csv(f, encoding='utf-8-sig', usecols=['tanggal']) for f in C.RAW.glob(C.POLA_PENJUALAN)]).tanggal.str[:7])
    s = s[~s.tanggal.dt.strftime('%Y-%m').isin(bulan_asli)]
    sep = s[s.tanggal.dt.strftime('%Y-%m') == '2026-09'].total.sum()
    return {
        'T01': M['nota'], 'T02': M['omzet'], 'T03': M['modal'], 'T04': M['laba'],
        'T05': round(M['margin'], 2), 'T06': round(M['aov'], 2), 'T07': M['rugi'],
        'T08': int((t.kasir == 'Admin').sum()), 'T09': int(M['n_max']),
        'T10': len(s), 'T11': int(s.total.sum()), 'T12': int(sep),
        'T13': round((M['omzet'] - sep) / sep * 100, 2),
        'T14': int(M['persediaan']), 'T15': round(M['doi'], 2),
        'T16': M['dead'], 'T17': int(M['dead_modal']), 'T18': M['kritis'],
        'T19': int((b.harga_jual <= b.harga_beli).sum()), 'T20': M['gudang_neg'], 'T21': M['pareto80'],
        'T22': 0, 'T23': 0, 'T24': 0,
    }


def baca_query():
    teks = (C.SQL / '03_pengujian.sql').read_text(encoding='utf-8')
    blok = re.split(r'^-- (T\d{2}) \| (.+)$', teks, flags=re.M)
    return [(blok[i], blok[i + 1].strip(), blok[i + 2].strip()) for i in range(1, len(blok), 3)]


def main():
    exp = harapan()
    hasil = []
    with load.koneksi() as conn, conn.cursor() as cur:
        for kode, desk, sql in baca_query():
            cur.execute(sql)
            nilai = cur.fetchone()[0]
            nilai = float(nilai) if nilai is not None else None
            e = float(exp[kode])
            ok = nilai is not None and abs(nilai - e) <= 0.01
            hasil.append({'kode': kode, 'pengujian': desk, 'hasil_query': nilai, 'nilai_sumber': e, 'status': 'Sesuai' if ok else 'TIDAK SESUAI'})
    conn.close()
    h = pd.DataFrame(hasil)
    out = C.ROOT / 'docs' / 'hasil_pengujian.csv'
    h.to_csv(out, index=False, encoding='utf-8-sig')
    pd.set_option('display.width', 160)
    print(h.to_string(index=False, formatters={'hasil_query': '{:,.2f}'.format, 'nilai_sumber': '{:,.2f}'.format}))
    n = (h.status == 'Sesuai').sum()
    print(f'\n{n}/{len(h)} pengujian sesuai; hasil disimpan di {out.relative_to(C.ROOT)}')
    if n != len(h):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
