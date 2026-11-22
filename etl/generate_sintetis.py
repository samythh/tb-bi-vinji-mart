"""Membangkitkan data penjualan sintetis Januari 2025 - September 2026.

Data asli yang tersedia hanya laporan penjualan Oktober 2026 (1.507 nota). Sesuai izin
dosen, bulan-bulan sebelumnya dibangkitkan mengikuti pola data asli tersebut:

* jumlah nota per hari: rata-rata Oktober x pola hari dalam seminggu x pola minggu ke-
  x indeks volume bulanan x faktor hari besar, lalu diacak dengan binomial negatif;
* indeks volume bulanan: (jumlah jenis barang terdaftar s.d. akhir bulan / jumlah
  s.d. akhir Oktober 2026)^ELASTISITAS_RAGAM, dari kolom tgl_masuk data barang;
* nilai nota dan margin: diambil acak (bootstrap) dari nota Oktober, nilai nota
  disesuaikan inflasi lalu dibulatkan ke Rp 500 seperti data asli;
* format nomor nota mengikuti DiaTa Kasir: yymmdd + kode akun (1/7) + nomor urut bulanan.

Hasil: data/sintetis/penjualan_sintetis_2025-01_2026-09.csv dan laporan_validasi.txt.
Kolomnya sama dengan data asli sehingga ETL memperlakukan keduanya dengan cara yang sama;
penanda sumber_data ('asli' / 'sintetis') ditambahkan saat ETL.
"""
import numpy as np
import pandas as pd
from scipy import stats

import config as C


def idn(x, d=0):
    """Format angka Indonesia: titik ribuan, koma desimal."""
    return f'{x:,.{d}f}'.replace(',', '#').replace('.', ',').replace('#', '.')


def baca_asli():
    t = pd.read_csv(C.FILE_PENJUALAN_ASLI, encoding='utf-8-sig', dtype={'nota': str}, parse_dates=['tanggal'])
    b = pd.read_csv(C.FILE_BARANG, encoding='utf-8-sig', dtype=str, keep_default_na=False)
    b['tgl_masuk'] = pd.to_datetime(b.tgl_masuk)
    return t, b


def faktor_pola(t):
    """Pola hari dalam seminggu dan minggu ke- dari Oktober, disusutkan ke arah 1."""
    d = t.groupby('tanggal').size()
    rata = d.mean()
    dow = d.groupby(d.index.dayofweek).mean() / rata
    mgg = d.groupby((d.index.day - 1) // 7 + 1).mean() / rata
    s = C.PENYUSUTAN_POLA
    return rata, (1 + s * (dow - 1)).to_dict(), (1 + s * (mgg - 1)).to_dict()


def indeks_volume(b, bulan):
    acuan = (b.tgl_masuk <= '2026-10-31').sum()
    akhir = bulan.to_timestamp(how='end')
    return ((b.tgl_masuk <= akhir).sum() / acuan) ** C.ELASTISITAS_RAGAM


def indeks_harga(bulan):
    selisih = (pd.Period('2026-10', 'M') - bulan).n
    return (1 + C.INFLASI_TAHUNAN) ** (-selisih / 12)


def faktor_hari_besar(tgl):
    hb, f = C.HARI_BESAR, C.FAKTOR
    for s in hb['idulfitri']:
        s = pd.Timestamp(s)
        off = (tgl - s).days
        if off in (0, 1):
            return f['idulfitri_tutup']
        if 2 <= off <= 5:
            return f['pasca_lebaran']
        if -7 <= off <= -1:
            return f['jelang_lebaran']
    for a, z in hb['ramadan']:
        if pd.Timestamp(a) <= tgl <= pd.Timestamp(z):
            return f['ramadan']
    if tgl.strftime('%Y-%m-%d') in hb['iduladha']:
        return f['iduladha']
    if tgl.strftime('%Y-%m-%d') in hb['tahun_baru']:
        return f['tahun_baru']
    return 1.0


def bangkitkan(t, b, rng):
    rata, f_dow, f_mgg = faktor_pola(t)
    pool_total = t.total.to_numpy(float)
    pool_margin = (t.pendapatan / t.total).to_numpy(float)
    n_admin = (t.kasir == 'Admin').sum()
    p_admin = n_admin / len(t)
    kode = t.nota.str[6]
    p_kode1 = ((kode == '1') & (t.kasir != 'Admin')).sum() / (len(t) - n_admin)

    baris = []
    for tgl in pd.date_range(C.SINTETIS_MULAI, C.SINTETIS_SELESAI, freq='D'):
        bln = tgl.to_period('M')
        lam = rata * f_dow[tgl.dayofweek] * f_mgg[(tgl.day - 1) // 7 + 1] * indeks_volume(b, bln) * faktor_hari_besar(tgl)
        if lam <= 0:
            continue
        r = C.NB_DISPERSI
        n = rng.negative_binomial(r, r / (r + lam))
        if n == 0:
            continue
        idx = rng.integers(0, len(pool_total), n)
        total = pool_total[idx] * indeks_harga(bln) * rng.uniform(0.97, 1.03, n)
        total = np.maximum(500, np.round(total / 500) * 500)
        modal = np.round(total * (1 - pool_margin[idx]))
        admin = rng.random(n) < p_admin
        k1 = rng.random(n) < p_kode1
        for i in range(n):
            baris.append((tgl, 'Admin' if admin[i] else 'Kasir', '1' if (admin[i] or k1[i]) else '7', int(modal[i]), int(total[i])))

    s = pd.DataFrame(baris, columns=['tanggal', 'kasir', 'kode', 'modal', 'total'])
    s['pendapatan'] = s.total - s.modal
    # nomor nota: nomor urut berjalan per bulan per kode akun; kode 7 memakai 3 digit
    s['bulan'] = s.tanggal.dt.to_period('M')
    s['urut'] = s.groupby(['bulan', 'kode']).cumcount() + 1
    lewat = (s.kode == '7') & (s.urut > 999)
    if lewat.any():
        s.loc[lewat, 'kode'] = '1'
        s['urut'] = s.groupby(['bulan', 'kode']).cumcount() + 1
    lebar = np.where(s.kode == '1', 4, 3)
    s['nota'] = [d.strftime('%y%m%d') + k + str(u).zfill(w) for d, k, u, w in zip(s.tanggal, s.kode, s.urut, lebar)]
    s = s.sort_values(['tanggal', 'nota']).reset_index(drop=True)
    s.insert(0, 'no', np.arange(1, len(s) + 1))
    return s[['no', 'tanggal', 'nota', 'kasir', 'modal', 'total', 'pendapatan']]


def validasi(t, s):
    """Membandingkan September 2026 sintetis dengan Oktober 2026 asli."""
    sep = s[s.tanggal.dt.to_period('M') == pd.Period('2026-09', 'M')]

    def ringkas(x):
        d = x.groupby('tanggal').size()
        return {
            'Nota per hari (rata-rata)': d.mean(),
            'Nota per hari (simpangan baku)': d.std(),
            'Nilai nota rata-rata (Rp)': x.total.mean(),
            'Nilai nota median (Rp)': x.total.median(),
            'Nota <= Rp 10.000 (%)': (x.total <= 10000).mean() * 100,
            'Margin kotor (%)': x.pendapatan.sum() / x.total.sum() * 100,
            'Nota rugi (%)': (x.pendapatan < 0).mean() * 100,
            'Porsi akun Admin (%)': (x.kasir == 'Admin').mean() * 100,
        }

    a, b = ringkas(t), ringkas(sep)
    ks = stats.ks_2samp(t.total, sep.total)

    def pola(x):
        """Nota per hari dibagi rata-rata bulannya, lalu dirata-ratakan per hari dalam seminggu."""
        d = x.groupby('tanggal').size()
        rel = d / d.groupby(d.index.to_period('M')).transform('mean')
        return rel.groupby(rel.index.dayofweek).mean()

    r_dow = np.corrcoef(pola(t), pola(s))[0, 1]

    bln = s.assign(bulan=s.tanggal.dt.to_period('M')).groupby('bulan').agg(
        hari=('tanggal', 'nunique'), nota=('nota', 'size'), omzet=('total', 'sum'), laba=('pendapatan', 'sum'))
    asli = t.assign(bulan=t.tanggal.dt.to_period('M')).groupby('bulan').agg(
        hari=('tanggal', 'nunique'), nota=('nota', 'size'), omzet=('total', 'sum'), laba=('pendapatan', 'sum'))
    bln = pd.concat([bln, asli])
    bln['margin_%'] = bln.laba / bln.omzet * 100
    bln['mom_%'] = bln.omzet.pct_change() * 100

    L = ['LAPORAN VALIDASI DATA SINTETIS VINJI MART',
         f'Dibangkitkan oleh etl/generate_sintetis.py (seed {C.SEED}); {idn(len(s))} nota, {s.tanggal.min():%d-%m-%Y} s.d. {s.tanggal.max():%d-%m-%Y}.',
         '', '1. September 2026 (sintetis) dibandingkan Oktober 2026 (asli)', '',
         f'{"Ukuran":34}{"Oktober asli":>16}{"Sept. sintetis":>16}']
    for k in a:
        L.append(f'{k:34}{idn(a[k], 1):>16}{idn(b[k], 1):>16}')
    L += ['', f'Uji Kolmogorov-Smirnov sebaran nilai nota: D = {idn(ks.statistic, 3)}, p = {idn(ks.pvalue, 3)} '
          f'({"tidak berbeda nyata" if ks.pvalue > 0.05 else "berbeda nyata"} pada alfa 5%).',
          f'Korelasi pola nota per hari dalam seminggu (seluruh data sintetis vs Oktober): r = {idn(r_dow, 2)}.',
          '', '2. Ringkasan bulanan (Oktober 2026 = data asli)', '',
          f'{"Bulan":10}{"Hari":>6}{"Nota":>8}{"Omzet (Rp)":>14}{"Laba (Rp)":>12}{"Margin%":>9}{"MoM%":>8}']
    for p, r in bln.iterrows():
        mom = '' if pd.isna(r['mom_%']) else f'{idn(r["mom_%"], 1):>8}'
        L.append(f'{str(p):10}{r.hari:6.0f}{idn(r.nota):>8}{idn(r.omzet):>14}{idn(r.laba):>12}{idn(r["margin_%"], 1):>9}{mom}')
    y25 = bln.loc[pd.Period('2025-01', 'M'):pd.Period('2025-09', 'M'), 'omzet'].sum()
    y26 = bln.loc[pd.Period('2026-01', 'M'):pd.Period('2026-09', 'M'), 'omzet'].sum()
    L += ['', f'YoY Januari-September: 2025 Rp {idn(y25)}; 2026 Rp {idn(y26)}; tumbuh {idn((y26 / y25 - 1) * 100, 1)}%.',
          '', 'Pemeriksaan:']
    cek = [
        ('modal + pendapatan = total', bool((s.modal + s.pendapatan == s.total).all())),
        ('nomor nota unik dan tidak bentrok dengan data asli', bool(s.nota.is_unique and not s.nota.isin(t.nota).any())),
        ('6 digit awal nota = tanggal (yymmdd)', bool((s.nota.str[:6] == s.tanggal.dt.strftime('%y%m%d')).all())),
        ('nilai nota kelipatan Rp 500', bool((s.total % 500 == 0).all())),
        ('tidak ada transaksi pada hari ke-1 dan ke-2 Idulfitri',
         bool(not s.tanggal.isin(pd.to_datetime(C.HARI_BESAR['idulfitri']) + pd.Timedelta(days=0)).any()
              and not s.tanggal.isin(pd.to_datetime(C.HARI_BESAR['idulfitri']) + pd.Timedelta(days=1)).any())),
        ('rentang tanggal Januari 2025 - September 2026', bool(s.tanggal.min() >= pd.Timestamp(C.SINTETIS_MULAI) and s.tanggal.max() <= pd.Timestamp(C.SINTETIS_SELESAI))),
    ]
    L += [f'[{"OK" if ok else "GAGAL"}] {k}' for k, ok in cek]
    return '\n'.join(L), all(ok for _, ok in cek)


def main():
    rng = np.random.default_rng(C.SEED)
    t, b = baca_asli()
    s = bangkitkan(t, b, rng)
    C.SINTETIS.mkdir(parents=True, exist_ok=True)
    s.assign(tanggal=s.tanggal.dt.strftime('%Y-%m-%d')).to_csv(C.FILE_PENJUALAN_SINTETIS, index=False, encoding='utf-8-sig')
    teks, ok = validasi(t, s)
    (C.SINTETIS / 'laporan_validasi.txt').write_text(teks + '\n', encoding='utf-8')
    print(teks)
    if not ok:
        raise SystemExit('Validasi data sintetis gagal')


if __name__ == '__main__':
    main()
