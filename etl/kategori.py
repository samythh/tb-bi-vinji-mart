"""Standardisasi kategori barang dengan aturan kata kunci nama barang.

Kategori dari DiaTa Kasir hanya terisi 18% dan sebagian besar tidak sesuai dengan nama
barangnya, sehingga aturan diterapkan ke semua barang:

1. kategori_manual.csv (hasil pemeriksaan manual, per kode barang) diutamakan;
2. kategori_aturan.csv dicocokkan berurutan menurut kolom `urutan`; aturan merek dan jenis
   barang diletakkan sebelum kata umum seperti rasa atau satuan;
3. barang yang tidak cocok dengan aturan mana pun menjadi "Belum Dikategorikan".

Kolom kategori_sumber mencatat asal kategori: 'manual', 'aturan', atau 'belum'.
"""
import re

import pandas as pd

import config as C

FILE_ATURAN = C.ROOT / 'etl' / 'kategori_aturan.csv'
FILE_MANUAL = C.ROOT / 'etl' / 'kategori_manual.csv'
BELUM = 'Belum Dikategorikan'


def muat_aturan():
    a = pd.read_csv(FILE_ATURAN, encoding='utf-8').sort_values('urutan')
    return [(r.kategori, re.compile(r'(?<![A-Z0-9])(' + r.pola + r')(?![A-Z0-9])')) for r in a.itertuples()]


def muat_manual():
    if not FILE_MANUAL.exists():
        return {}
    m = pd.read_csv(FILE_MANUAL, encoding='utf-8', dtype=str)
    return dict(zip(m.kode_barang, m.kategori))


def normalkan(nama):
    s = str(nama).upper().replace('-', ' ').replace('_', ' ')
    s = re.sub(r'(\d+)\s*(ML|GR|G|LT|LTR|KG|PCS)\b', r'\1 \2', s)
    return re.sub(r'\s+', ' ', s).strip()


def kategorikan(barang):
    """barang: DataFrame dengan kolom kode_barang dan nama_barang."""
    aturan, manual = muat_aturan(), muat_manual()
    kat, sumber = [], []
    for kode, nama in zip(barang.kode_barang, barang.nama_barang):
        if kode in manual:
            kat.append(manual[kode]); sumber.append('manual'); continue
        n = normalkan(nama)
        hasil = next((k for k, rx in aturan if rx.search(n)), None)
        kat.append(hasil or BELUM)
        sumber.append('aturan' if hasil else 'belum')
    return pd.Series(kat, index=barang.index), pd.Series(sumber, index=barang.index)
