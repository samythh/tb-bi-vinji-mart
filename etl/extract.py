"""Extract: membaca ekspor DiaTa Kasir (asli) dan data sintetis apa adanya.

Tidak ada perubahan nilai pada tahap ini; semua kolom dibaca sebagai teks agar tahap
transform yang memutuskan cara membersihkan dan mengonversinya.
"""
import re

import pandas as pd

import config as C


def penjualan():
    asli = pd.read_csv(C.FILE_PENJUALAN_ASLI, encoding='utf-8-sig', dtype=str, keep_default_na=False)
    asli['sumber_data'] = 'asli'
    frames = [asli]
    if C.FILE_PENJUALAN_SINTETIS.exists():
        sin = pd.read_csv(C.FILE_PENJUALAN_SINTETIS, encoding='utf-8-sig', dtype=str, keep_default_na=False)
        sin['sumber_data'] = 'sintetis'
        frames.append(sin)
    return pd.concat(frames, ignore_index=True)


def barang():
    """Semua ekspor data barang, diurutkan dari yang terlama. Setiap file = satu snapshot."""
    snapshot = []
    for f in sorted(C.RAW.glob(C.POLA_BARANG)):
        m = re.search(r'(\d{4}-\d{2}-\d{2})', f.name)
        if not m:
            raise ValueError(f'Tanggal snapshot tidak ditemukan pada nama file {f.name}')
        b = pd.read_csv(f, encoding='utf-8-sig', dtype=str, keep_default_na=False)
        snapshot.append((pd.Timestamp(m.group(1)), b))
    if not snapshot:
        raise FileNotFoundError(f'Tidak ada file {C.POLA_BARANG} di {C.RAW}')
    return sorted(snapshot, key=lambda x: x[0])
