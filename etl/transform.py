"""Transform: membersihkan data dan membentuk tabel dimensi dan fakta (star schema).

Aturan transformasi mengikuti kamus data Milestone 2 dan rancangan Milestone 3.
Setiap baris yang ditolak dicatat di data/staging/log_penolakan.csv beserta alasannya.
"""
import numpy as np
import pandas as pd

import config as C
import kategori as K

NAMA_HARI = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
NAMA_BULAN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus',
              'September', 'Oktober', 'November', 'Desember']
KASIR = {'Kasir': 1, 'Admin': 2}


def id_tanggal(tgl):
    return tgl.dt.strftime('%Y%m%d').astype(int)


# ------------------------------------------------------------------ dimensi tanggal
def keterangan_hari_besar(tgl):
    hb = C.HARI_BESAR
    for s in hb['idulfitri']:
        off = (tgl - pd.Timestamp(s)).days
        if off in (0, 1):
            return 'Idulfitri'
        if -7 <= off <= -1:
            return 'Jelang Lebaran'
    for a, z in hb['ramadan']:
        if pd.Timestamp(a) <= tgl <= pd.Timestamp(z):
            return 'Ramadan'
    s = tgl.strftime('%Y-%m-%d')
    if s in hb['iduladha']:
        return 'Iduladha'
    if s in hb['tahun_baru']:
        return 'Tahun Baru'
    return ''


def dim_tanggal():
    t = pd.DataFrame({'tanggal': pd.date_range(C.TANGGAL_AWAL, C.TANGGAL_AKHIR, freq='D')})
    t['id_tanggal'] = id_tanggal(t.tanggal)
    t['hari'] = t.tanggal.dt.dayofweek + 1                      # 1 = Senin, untuk mengurutkan nama_hari
    t['nama_hari'] = t.tanggal.dt.dayofweek.map(dict(enumerate(NAMA_HARI)))
    t['tanggal_ke'] = t.tanggal.dt.day
    t['minggu_ke'] = (t.tanggal.dt.day - 1) // 7 + 1             # minggu ke-1 s.d. ke-5 dalam bulan
    t['bulan'] = t.tanggal.dt.month
    t['nama_bulan'] = t.bulan.map(dict(enumerate(NAMA_BULAN, 1)))
    t['kuartal'] = t.tanggal.dt.quarter
    t['tahun'] = t.tanggal.dt.year
    t['tahun_bulan'] = t.tanggal.dt.strftime('%Y-%m')
    t['is_akhir_pekan'] = t.tanggal.dt.dayofweek >= 5
    t['hari_besar'] = t.tanggal.map(keterangan_hari_besar)
    return t[['id_tanggal', 'tanggal', 'hari', 'nama_hari', 'tanggal_ke', 'minggu_ke', 'bulan', 'nama_bulan',
              'kuartal', 'tahun', 'tahun_bulan', 'is_akhir_pekan', 'hari_besar']]


def dim_kasir():
    return pd.DataFrame({'id_kasir': list(KASIR.values()), 'peran': list(KASIR.keys())})


# ------------------------------------------------------------------ fakta penjualan
def fact_penjualan(raw, tolak):
    p = raw.copy()
    p['nota'] = p.nota.str.strip()
    for c in ['modal', 'total', 'pendapatan']:
        # CSV hasil ekstraksi sudah berupa angka tanpa pemisah ribuan
        p[c] = pd.to_numeric(p[c].str.strip(), errors='coerce')

    def buang(mask, alasan):
        nonlocal p
        if mask.any():
            tolak.append(p.loc[mask].assign(tabel='fact_penjualan_nota', alasan=alasan))
            p = p.loc[~mask]

    buang(~p.nota.str.fullmatch(r'\d{10,11}'), 'format nomor nota tidak valid')
    p['tgl_nota'] = pd.to_datetime(p.nota.str[:6], format='%y%m%d', errors='coerce')
    buang(p.tgl_nota.isna(), 'tanggal pada nomor nota tidak valid')
    buang(p.tgl_nota != pd.to_datetime(p.tanggal, errors='coerce'), 'tanggal nota tidak sama dengan kolom tanggal')
    buang(p[['modal', 'total']].isna().any(axis=1) | (p.total < 0) | (p.modal < 0), 'modal/total kosong atau negatif')
    buang(~p.kasir.isin(list(KASIR)), 'peran kasir tidak dikenal')
    buang(p.nota.duplicated(keep='first'), 'nomor nota ganda')

    f = pd.DataFrame({
        'no_nota': p.nota,
        'id_tanggal': id_tanggal(p.tgl_nota),
        'id_kasir': p.kasir.map(KASIR),
        'modal': p.modal.round().astype('int64'),
        'total': p.total.round().astype('int64'),
    })
    f['laba_kotor'] = f.total - f.modal          # nilai negatif dipertahankan (nota rugi)
    selisih = (p.pendapatan.round().astype('int64') != f.laba_kotor).sum()
    f['jumlah_nota'] = 1
    f['sumber_data'] = p.sumber_data.values
    return f.sort_values('id_tanggal', kind='stable').reset_index(drop=True), int(selisih)


# ------------------------------------------------------------------ barang dan persediaan
def bersihkan_kode(b):
    kode = b.kode.str.replace(r'\s+', '', regex=True).str.upper()
    kosong = (kode == '') | kode.str.fullmatch('0+')
    kode = kode.where(~kosong, 'TK' + b.no.str.zfill(4))           # TK = tanpa kode
    urut = kode.groupby(kode).cumcount()
    return kode.where(urut == 0, kode + '-' + (urut + 1).astype(str)), int(kosong.sum()), int((urut > 0).sum())


def baku_satuan(s):
    s = s.str.strip().str.upper()
    s = s.where(~s.str.fullmatch(r'\d+|Q|'), 'PCS')                # angka/isian keliru -> PCS
    return s.replace({'1 KOTAK': 'KOTAK', 'BUNDLING': 'PAKET'})


def dim_barang(raw):
    b = raw.copy()
    kode, n_tanpa, n_ganda = bersihkan_kode(b)
    d = pd.DataFrame({
        'id_barang': np.arange(1, len(b) + 1),
        'kode_barang': kode,
        'nama_barang': b.nama.str.strip().str.replace(r'\s+', ' ', regex=True).str.upper(),
        'kategori_asal': b.kategori.str.strip().replace('', None),
        'satuan': baku_satuan(b.satuan),
        'tgl_terdaftar': pd.to_datetime(b.tgl_masuk),
    })
    d['kategori'], d['kategori_sumber'] = K.kategorikan(d)
    info = {'kode_tanpa': n_tanpa, 'kode_ganda': n_ganda}
    return d[['id_barang', 'kode_barang', 'nama_barang', 'kategori', 'kategori_sumber', 'kategori_asal',
              'satuan', 'tgl_terdaftar']], info


def fact_persediaan(raw, dim_b, tgl_snapshot):
    b = raw.copy()
    num = ['harga_beli', 'harga_jual', 'stok_awal', 'stok_terjual', 'stok_sisa', 'stok_gudang']
    for c in num:
        b[c] = pd.to_numeric(b[c].str.replace(',', '.', regex=False), errors='coerce').fillna(0).round().astype('int64')
    f = pd.DataFrame({'id_barang': dim_b.id_barang.values, 'id_tanggal_snapshot': int(tgl_snapshot.strftime('%Y%m%d'))})
    for c in num:
        f[c] = b[c].values
    f['nilai_persediaan'] = f.stok_sisa.clip(lower=0) * f.harga_beli
    f['omzet_kumulatif'] = f.harga_jual * f.stok_terjual
    f['margin_persen'] = np.where(f.harga_jual > 0, (f.harga_jual - f.harga_beli) / f.harga_jual.where(f.harga_jual > 0) * 100, np.nan).round(2)
    f['umur_hari'] = (tgl_snapshot - dim_b.tgl_terdaftar).dt.days.values
    f['flag_dead_stock'] = (f.stok_terjual == 0) & (f.umur_hari >= C.DEAD_STOCK_HARI)
    f['flag_harga_salah'] = f.harga_jual <= f.harga_beli
    q = f.stok_terjual.quantile(C.KRITIS_KUANTIL)
    f['flag_stok_kritis'] = (f.stok_terjual >= q) & (f.stok_sisa <= C.KRITIS_STOK_MAKS)
    f['flag_gudang_negatif'] = f.stok_gudang < 0
    return f


def jalankan(raw_penjualan, raw_barang, tgl_snapshot):
    tolak = []
    fp, selisih = fact_penjualan(raw_penjualan, tolak)
    db, info = dim_barang(raw_barang)
    fs = fact_persediaan(raw_barang, db, tgl_snapshot)
    log = pd.concat(tolak, ignore_index=True) if tolak else pd.DataFrame(columns=['tabel', 'alasan'])
    info.update(selisih_pendapatan=selisih, ditolak=len(log))
    return {
        'dim_tanggal': dim_tanggal(),
        'dim_kasir': dim_kasir(),
        'dim_barang': db,
        'fact_penjualan_nota': fp,
        'fact_persediaan_snapshot': fs,
    }, log, info
