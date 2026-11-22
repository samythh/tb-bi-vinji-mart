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
    b = pd.read_csv(C.FILE_BARANG, encoding='utf-8-sig', dtype=str, keep_default_na=False)
    m = re.search(r'(\d{4}-\d{2}-\d{2})', C.FILE_BARANG.name)
    if not m:
        raise ValueError(f'Tanggal snapshot tidak ditemukan pada nama file {C.FILE_BARANG.name}')
    return b, pd.Timestamp(m.group(1))
