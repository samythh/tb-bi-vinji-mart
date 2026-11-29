# Dashboard Power BI - Vinji Mart (`VinjiMart_BI`)

Folder ini memuat proyek Power BI Desktop (**PBIP**, format **TMDL** + **PBIR**) untuk sistem Business Intelligence Vinji Mart, dibangun sesuai rancangan **Tabel 4.17 Milestone 3 (Design)**.

## Cara Membuka, Memuat Data (Refresh), dan Menyimpan `.pbix`

1. Pastikan container PostgreSQL lokal berjalan dan data mart sudah dimuat:
   ```bash
   docker compose up -d
   python etl/run_etl.py
   python etl/uji_data.py   # pastikan 24/24 Sesuai
   ```
2. Buka berkas **`dashboard/VinjiMart_BI.pbip`** menggunakan **Power BI Desktop**.
3. Klik tombol **Refresh** pada ribbon **Home** untuk memuat seluruh tabel dari PostgreSQL (`localhost:5433`, basis data `vinjimart`, skema `mart`):
   - Pilih tab **Database** saat diminta kredensial, lalu masukkan:
     - **User name:** `bi`
     - **Password:** `bi_vinjimart`
   - Jika muncul peringatan *Unable to connect using an encrypted connection*, klik **OK** (container PostgreSQL lokal tidak memakai sertifikat TLS).
4. Setelah data berhasil dimuat dan keempat halaman tampil lengkap, simpan sebagai berkas tunggal `.pbix` melalui **File → Save as → Power BI report files (*.pbix)** dengan nama:
   `dashboard/VinjiMart_BI.pbix`
   *(Mode **Import** menanamkan seluruh 25.935 baris penjualan dan 2.421 barang di dalam berkas `.pbix`, sehingga berkas tersebut dapat dibuka di laptop lain tanpa menjalankan Docker/PostgreSQL).*

## Struktur Model Semantik (Star Schema / Fact Constellation)

| Tabel | Peran | Relasi | Catatan |
|---|---|---|---|
| `dim_tanggal` | Dimensi waktu (730 baris, 2025 sampai 2026; ETL memperluas otomatis ke tahun penuh data terbaru) | 1 → * `fact_penjualan_nota[id_tanggal]`<br>1 → * `fact_persediaan_snapshot[id_tanggal_snapshot]` | Ditandai sebagai **Date Table** (`dataCategory: Time`, `isKey: tanggal`); `nama_hari` diurutkan oleh `hari`, `nama_bulan` diurutkan oleh `bulan`. |
| `dim_kasir` | Dimensi peran akun (2 baris: `Kasir`, `Admin`) | 1 → * `fact_penjualan_nota[id_kasir]` | Dua akun kasir digabung menjadi peran `Kasir`. |
| `dim_barang` | Dimensi produk (2.421 baris, SCD Type 1) | 1 → * `fact_persediaan_snapshot[id_barang]` | Kategori terisi 93,8% (2.254 aturan + 16 manual). Kolom terhitung `peringkat_omzet` (peringkat omzet kumulatif pada snapshot terbaru) menjadi sumbu X kontinu diagram Pareto. |
| `fact_penjualan_nota` | Fakta transaksi per nota (25.935 baris) | * → 1 `dim_tanggal`, `dim_kasir` | Ditambah kolom terhitung `kelompok_nilai_nota` & `urutan_kelompok_nilai` untuk histogram 5 rentang nilai nota. |
| `fact_persediaan_snapshot` | Fakta snapshot persediaan (2.421 baris, 16 Nov 2026) | * → 1 `dim_barang`, `dim_tanggal` | Ditambah kolom terhitung `tanggal_snapshot = RELATED(dim_tanggal[tanggal])` untuk slicer tanggal snapshot dan `is_snapshot_terakhir` untuk filter tabel halaman 4. Fakta **semi-aditif**: semua kolom angka `summarizeBy: none`, measure selalu memakai satu snapshot (`[Snapshot Aktif]`). |
| `_Measures` | Tabel khusus seluruh measure DAX (51 measure, termasuk `Snapshot Aktif` dan `Bulan Aktif` yang disembunyikan) | Tidak ada | Dikelompokkan dalam 5 folder: `01 Penjualan`, `02 Produk & Pareto`, `03 Persediaan`, `04 Kualitas & Harga`, `05 Teks Tampilan`. |

## Daftar 4 Halaman Dashboard

Rancangan mengikuti Tabel 4.17 Milestone 3 dengan lima penyempurnaan hasil tinjauan pengguna (29 November 2026):
kartu halaman 1 menampilkan bulan aktif, target Milestone 2 tampil di bawah kartu, treemap diganti grafik batang,
tabel stok kritis pindah ke halaman 2 (boleh dilihat kasir), dan halaman 3 mendapat grafik porsi modal dibanding porsi omzet.
Header setiap halaman menampilkan tanggal data terakhir (measure `Info Data`).

| Halaman | Visual | Measure Utama | Slicer |
|---|---|---|---|
| **1. Ringkasan Penjualan** | Kotak bulan aktif; 7 kartu KPI bulan aktif dengan baris target omzet dan margin; garis omzet bulanan asli dan sintetis (drill down ke tanggal, tooltip laba, margin, nota); sebaran nilai nota; rata-rata nota per hari menurut hari dan minggu ke- (bulan aktif) | `Omzet Bulan Aktif`, `Laba Kotor Bulan Aktif`, `Margin Bulan Aktif`, `Nota Bulan Aktif`, `AOV Bulan Aktif`, `Growth MoM`, `Growth YoY`, `Nota per Hari Bulan Aktif`, `Periode KPI`, `Status Omzet`, `Status Margin` | `tahun_bulan`, `sumber_data`, `peran` |
| **2. Produk dan Kategori** | 4 kartu (omzet kumulatif, barang Pareto, porsi, stok kritis dengan target); batang 10 barang teratas; batang omzet per kategori; diagram Pareto; tabel barang laris berstok kritis | `Omzet Kumulatif`, `Omzet Top 10 Barang`, `% Kumulatif Peringkat`, `Jumlah Barang Pareto 80%`, `Porsi Barang Pareto 80%`, `Jumlah Stok Kritis` | `kategori` |
| **3. Persediaan** | Kotak peringatan akurasi stok; 4 kartu dengan target DOI dan dead stock; batang porsi modal dan porsi omzet per kategori; tabel dead stock | `Nilai Persediaan`, `Days of Inventory` (seluruh toko), `Jumlah Dead Stock`, `Modal Dead Stock`, `% Modal Kategori`, `% Omzet Kategori`, `Status DOI`, `Status Dead Stock` | `kategori`, `tanggal_snapshot` |
| **4. Kontrol Harga dan Kualitas** | Gauge kelengkapan kategori (target 100% sesuai Milestone 2); kartu barang margin ≤ 0 dan stok gudang negatif dengan target; tabel barang `flag_harga_salah = TRUE` pada `is_snapshot_terakhir = TRUE` | `Kelengkapan Kategori %`, `Barang Margin <= 0`, `Stok Gudang Negatif`, `Status Harga`, `Status Gudang` | `kategori`, `kategori_sumber` |

### Measure tambahan (bulan aktif, porsi kategori, teks tampilan)
```dax
Bulan Aktif =   -- disembunyikan
VAR MaxId = CALCULATE(MAX(fact_penjualan_nota[id_tanggal]), ALLSELECTED(dim_tanggal), ALLSELECTED(fact_penjualan_nota))
RETURN LOOKUPVALUE(dim_tanggal[tahun_bulan], dim_tanggal[id_tanggal], MaxId)

Omzet Bulan Aktif = VAR b = [Bulan Aktif] RETURN CALCULATE([Total Omzet], dim_tanggal[tahun_bulan] = b)
-- pola yang sama: Laba Kotor Bulan Aktif, Nota Bulan Aktif, Nota per Hari Bulan Aktif
Margin Bulan Aktif = DIVIDE([Laba Kotor Bulan Aktif], [Omzet Bulan Aktif])
AOV Bulan Aktif = DIVIDE([Omzet Bulan Aktif], [Nota Bulan Aktif])

% Omzet Kategori = DIVIDE([Omzet Kumulatif], CALCULATE([Omzet Kumulatif], ALLSELECTED(dim_barang)))
% Modal Kategori = DIVIDE([Nilai Persediaan], CALCULATE([Nilai Persediaan], ALLSELECTED(dim_barang)))

-- 05 Teks Tampilan: Periode KPI, Info Data, Status Omzet, Status Margin, Status DOI,
-- Status Dead Stock, Status Stok Kritis, Status Harga, Status Gudang (lihat _Measures.tmdl)
```

## Daftar Rumus Measure DAX (`_Measures`)

### 01 Penjualan
```dax
Total Omzet = SUM(fact_penjualan_nota[total])
Total Modal = SUM(fact_penjualan_nota[modal])
Laba Kotor = SUM(fact_penjualan_nota[laba_kotor])
Margin % = DIVIDE([Laba Kotor], [Total Omzet], 0)
Jumlah Nota = SUM(fact_penjualan_nota[jumlah_nota])
AOV = DIVIDE([Total Omzet], [Jumlah Nota], 0)
Nota per Hari = DIVIDE([Jumlah Nota], DISTINCTCOUNT(fact_penjualan_nota[id_tanggal]), 0)
Nota Tertinggi Harian = MAXX(VALUES(dim_tanggal[tanggal]), [Jumlah Nota])
Jumlah Nota Rugi = CALCULATE([Jumlah Nota], fact_penjualan_nota[laba_kotor] < 0)

Omzet Bulan Lalu =
VAR MaxTgl = CALCULATE(MAX(dim_tanggal[tanggal]), fact_penjualan_nota)
VAR AkhirBln = EOMONTH(MaxTgl, 0)
VAR AwalBln = DATE(YEAR(AkhirBln), MONTH(AkhirBln), 1)
RETURN
    CALCULATE(
        [Total Omzet],
        REMOVEFILTERS(fact_penjualan_nota[sumber_data]),
        DATEADD(DATESBETWEEN(dim_tanggal[tanggal], AwalBln, AkhirBln), -1, MONTH)
    )

Growth MoM =
VAR MaxTgl = CALCULATE(MAX(dim_tanggal[tanggal]), fact_penjualan_nota)
VAR AkhirBln = EOMONTH(MaxTgl, 0)
VAR AwalBln = DATE(YEAR(AkhirBln), MONTH(AkhirBln), 1)
VAR OmzetIni = CALCULATE([Total Omzet], DATESBETWEEN(dim_tanggal[tanggal], AwalBln, AkhirBln))
VAR OmzetLalu = [Omzet Bulan Lalu]
RETURN
    IF(NOT ISBLANK(OmzetLalu) && OmzetLalu > 0, DIVIDE(OmzetIni - OmzetLalu, OmzetLalu))

Omzet Tahun Lalu =
VAR MaxTgl = CALCULATE(MAX(dim_tanggal[tanggal]), fact_penjualan_nota)
VAR AkhirBln = EOMONTH(MaxTgl, 0)
VAR AwalBln = DATE(YEAR(AkhirBln), MONTH(AkhirBln), 1)
RETURN
    CALCULATE(
        [Total Omzet],
        REMOVEFILTERS(fact_penjualan_nota[sumber_data]),
        SAMEPERIODLASTYEAR(DATESBETWEEN(dim_tanggal[tanggal], AwalBln, AkhirBln))
    )

Growth YoY =
VAR MaxTgl = CALCULATE(MAX(dim_tanggal[tanggal]), fact_penjualan_nota)
VAR AkhirBln = EOMONTH(MaxTgl, 0)
VAR AwalBln = DATE(YEAR(AkhirBln), MONTH(AkhirBln), 1)
VAR OmzetIni = CALCULATE([Total Omzet], DATESBETWEEN(dim_tanggal[tanggal], AwalBln, AkhirBln))
VAR OmzetLalu = [Omzet Tahun Lalu]
RETURN
    IF(NOT ISBLANK(OmzetLalu) && OmzetLalu > 0, DIVIDE(OmzetIni - OmzetLalu, OmzetLalu))
```

### Aturan semi-aditif (Kimball)

`fact_persediaan_snapshot` adalah *periodic snapshot*. Stok, nilai persediaan, dan omzet kumulatif boleh
dijumlahkan antarbarang, tetapi tidak boleh dijumlahkan antartanggal snapshot. Karena itu setiap measure
persediaan menyaring ke satu snapshot, yaitu snapshot terbaru di dalam filter yang dipilih:

```dax
Snapshot Aktif = CALCULATE(MAX(fact_persediaan_snapshot[id_tanggal_snapshot]), ALLSELECTED(fact_persediaan_snapshot))   -- disembunyikan
```

`Omzet Kumulatif` adalah **perkiraan** (harga jual terbaru × stok terjual sejak barang terdaftar), bukan omzet
dari nota. Label di dashboard memberi keterangan "Perkiraan".

### 02 Produk & Pareto
```dax
Omzet Kumulatif =
VAR s = [Snapshot Aktif]
RETURN CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s)

Omzet Top 10 Barang =
VAR s = [Snapshot Aktif]
VAR Peringkat =
    RANKX(ALLSELECTED(dim_barang[nama_barang]),
          CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s), , DESC, Dense)
RETURN
    IF(Peringkat <= 10, [Omzet Kumulatif])

% Kumulatif =
VAR TotalOmzet = CALCULATE([Omzet Kumulatif], ALLSELECTED(dim_barang[nama_barang]))
VAR Kumulatif =
    CALCULATE(
        [Omzet Kumulatif],
        WINDOW(
            1, ABS,
            0, REL,
            ALLSELECTED(dim_barang[nama_barang]),
            ORDERBY([Omzet Kumulatif], DESC, dim_barang[nama_barang], ASC)
        )
    )
RETURN
    IF(NOT ISBLANK([Omzet Kumulatif]) && TotalOmzet > 0, DIVIDE(Kumulatif, TotalOmzet))

Jumlah Barang Pareto 80% =
VAR s = [Snapshot Aktif]
VAR TabelBarang =
    ADDCOLUMNS(
        VALUES(dim_barang[id_barang]),
        "@Omzet", CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s)
    )
VAR TotalOmzet = SUMX(TabelBarang, [@Omzet])
VAR DiBawah80 =
    COUNTROWS(
        FILTER(
            TabelBarang,
            VAR CurOmz = [@Omzet]
            VAR CurId = dim_barang[id_barang]
            VAR Kum =
                SUMX(
                    FILTER(
                        TabelBarang,
                        [@Omzet] > CurOmz || ([@Omzet] = CurOmz && dim_barang[id_barang] <= CurId)
                    ),
                    [@Omzet]
                )
            RETURN Kum <= 0.8 * TotalOmzet
        )
    )
RETURN
    IF(TotalOmzet > 0, MIN(DiBawah80 + 1, COUNTROWS(TabelBarang)), 0)

Porsi Barang Pareto 80% = DIVIDE([Jumlah Barang Pareto 80%], [Total Barang], 0)

% Kumulatif Peringkat =
VAR r = MAX(dim_barang[peringkat_omzet])
VAR s = [Snapshot Aktif]
VAR Total = CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s, ALLSELECTED(dim_barang))
VAR Kum = CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s, ALLSELECTED(dim_barang), dim_barang[peringkat_omzet] <= r)
RETURN IF(NOT ISBLANK([Omzet Kumulatif]), DIVIDE(Kum, Total))
```

### 03 Persediaan
```dax
Nilai Persediaan =
VAR s = [Snapshot Aktif]
RETURN CALCULATE(SUM(fact_persediaan_snapshot[nilai_persediaan]), fact_persediaan_snapshot[id_tanggal_snapshot] = s)

HPP Harian Asli =
CALCULATE(
    DIVIDE(SUM(fact_penjualan_nota[modal]), DISTINCTCOUNT(fact_penjualan_nota[id_tanggal])),
    REMOVEFILTERS(dim_tanggal),
    fact_penjualan_nota[sumber_data] = "asli"
)

Days of Inventory = DIVIDE(CALCULATE([Nilai Persediaan], REMOVEFILTERS(dim_barang)), [HPP Harian Asli], 0)   -- selalu seluruh toko
Jumlah Dead Stock =
VAR s = [Snapshot Aktif]
RETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_dead_stock] = TRUE())

Modal Dead Stock =
VAR s = [Snapshot Aktif]
RETURN CALCULATE(SUM(fact_persediaan_snapshot[nilai_persediaan]), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_dead_stock] = TRUE())

Jumlah Stok Kritis =
VAR s = [Snapshot Aktif]
RETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_stok_kritis] = TRUE())

Total Barang =
VAR s = [Snapshot Aktif]
RETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s)
```

### 04 Kualitas & Harga
```dax
Barang Margin <= 0 =
VAR s = [Snapshot Aktif]
RETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_harga_salah] = TRUE())

Kelengkapan Kategori % = DIVIDE(CALCULATE(COUNTROWS(dim_barang), dim_barang[kategori_sumber] <> "belum"), COUNTROWS(dim_barang), 0)
Batas Min Gauge = 0
Batas Maks Gauge = 1
Target Kelengkapan = 1   -- target Milestone 2: 100%

Stok Gudang Negatif =
VAR s = [Snapshot Aktif]
RETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_gudang_negatif] = TRUE())
```

## Nilai Acuan Pengujian Dashboard vs Query (`sql/03_pengujian.sql`)

| Kode | Filter Slicer | Measure / Visual | Nilai Diharapkan |
|---|---|---|---|
| T01 | `sumber_data = asli` (`2026-10`) | `Jumlah Nota` | `1.507` |
| T02 | `tahun_bulan = 2026-10` | `Total Omzet` | `Rp 25.117.600` |
| T03 | `tahun_bulan = 2026-10` | `Total Modal` | `Rp 21.483.265` |
| T04 | `tahun_bulan = 2026-10` | `Laba Kotor` | `Rp 3.634.335` |
| T05 | `tahun_bulan = 2026-10` | `Margin %` | `14,47%` |
| T06 | `tahun_bulan = 2026-10` | `AOV` | `Rp 16.667` (`16.667,29`) |
| T07 | `tahun_bulan = 2026-10` | `Jumlah Nota Rugi` | `3` |
| T08 | `tahun_bulan = 2026-10`, `peran = Admin` | `Jumlah Nota` | `21` |
| T09 | `tahun_bulan = 2026-10` | `Nota Tertinggi Harian` | `79` |
| T10 | `sumber_data = sintetis` | `Jumlah Nota` | `24.428` |
| T11 | `sumber_data = sintetis` | `Total Omzet` | `Rp 402.795.500` |
| T12 | `tahun_bulan = 2026-09` | `Total Omzet` | `Rp 22.619.500` |
| T13 | `tahun_bulan = 2026-10` (atau default) | `Growth MoM` | `+11,04%` |
| T14 | Hal. Persediaan (default) | `Nilai Persediaan` | `Rp 63.974.232` |
| T15 | Hal. Persediaan (default) | `Days of Inventory` | `92,31 hari` |
| T16 | Hal. Persediaan (default) | `Jumlah Dead Stock` | `161` |
| T17 | Hal. Persediaan (default) | `Modal Dead Stock` | `Rp 7.864.322` |
| T18 | Hal. Produk dan Kategori (default) | `Jumlah Stok Kritis` | `197` |
| T19 | Hal. Kontrol Harga (default) | `Barang Margin <= 0` | `63` |
| T20 | Hal. Kontrol Harga (default) | `Stok Gudang Negatif` | `2.036` |
| T21 | Hal. Produk & Kategori (default) | `Jumlah Barang Pareto 80%` | `506` |
