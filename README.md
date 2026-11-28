# Tugas Besar BI — Vinji Mart

Tugas besar mata kuliah Business Intelligence, Kelompok 8 kelas B, Departemen Sistem Informasi FTI Universitas Andalas.

**Judul proyek:** Implementasi Business Intelligence melalui Dashboard untuk Visualisasi dan Analisis Penjualan, Produk, dan Persediaan pada Vinji Mart.

Objeknya Vinji Mart, minimarket di Padang Timur yang memakai aplikasi kasir web DiaTa Kasir. Pipeline-nya: ETL Python/Pandas → CSV staging → data mart PostgreSQL (star schema) → dashboard Power BI.

## Isi repo

| Folder / berkas | Isi |
|---|---|
| `data/raw/` | Ekspor DiaTa Kasir: penjualan Oktober 2026 dan data barang 16 November 2026 |
| `data/sintetis/` | Penjualan sintetis Januari 2025–September 2026 dan laporan validasinya |
| `data/staging/` | Hasil transform: 3 dimensi, 2 fakta, dan log penolakan (siap dimuat) |
| `etl/` | Generator data sintetis, ETL (extract, transform, kategori, load), dan pengujian |
| `sql/` | DDL data mart, view pendukung dashboard, dan query pengujian |
| `docs/` | Dokumen Milestone 1–3 (docx + pdf) dan hasil pengujian |
| `scripts/` | Pembangun dokumen milestone dan gambar |
| `gambar/` | Diagram arsitektur, star schema, ETL design, dan grafik |
| `templates/` | Cover dan daftar isi kerangka dokumen |
| `docker-compose.yml` | PostgreSQL 16 untuk data mart (port 5433) |
| `requirements.txt` | Pustaka Python |
| `arsip/` | Riwayat pengerjaan (lihat di bawah) |

## Menjalankan ETL

Kebutuhan: Python 3.11+ dan Docker Desktop.

```bash
pip install -r requirements.txt
docker compose up -d                 # PostgreSQL di localhost:5433 (db vinjimart, user bi)
python etl/generate_sintetis.py      # opsional: membangkitkan ulang data sintetis (hasil selalu sama, seed 2026)
python etl/run_etl.py                # extract -> transform -> data/staging -> load ke skema mart
python etl/uji_data.py               # 24 pengujian: hasil query vs data sumber -> docs/hasil_pengujian.csv
```

Koneksi bisa diubah lewat variabel lingkungan `VINJI_DB_HOST`, `VINJI_DB_PORT`, `VINJI_DB_NAME`, `VINJI_DB_USER`, `VINJI_DB_PASSWORD`. Kata sandi bawaan hanya untuk basis data lokal.

Pembaruan mingguan: simpan ekspor baru di `data/raw/` (`penjualan_vinjimart_<bulan>.csv`, `master_barang_vinjimart_<yyyy-mm-dd>.csv`), lalu jalankan `run_etl.py` dan `uji_data.py`. Data sintetis pada bulan yang sudah memiliki ekspor asli otomatis diganti, dan setiap ekspor data barang menjadi satu snapshot persediaan.

## Data mart

- `fact_penjualan_nota` — grain satu nota (25.935 nota: 1.507 asli Oktober 2026, 24.428 sintetis).
- `fact_persediaan_snapshot` — grain satu barang per tanggal ekspor (2.421 barang, snapshot 16 November 2026).
- `dim_tanggal` (2025–2026), `dim_kasir` (Kasir/Admin), `dim_barang` (SCD Type 1).
- View: `v_penjualan_harian`, `v_penjualan_bulanan` (MoM, YoY), `v_kpi_persediaan`.

Kategori barang dari DiaTa hanya terisi 18% dan banyak yang tidak sesuai, jadi ETL menetapkan ulang kategori dengan aturan kata kunci (`etl/kategori_aturan.csv`) dan koreksi manual (`etl/kategori_manual.csv`): 93,8% barang (98,2% omzet) terkategori, ketepatan 94% pada dua sampel uji 100 barang.

## Data sumber

- `penjualan_vinjimart_okt2026.csv` — laporan penjualan harian DiaTa Kasir 1–31 Oktober 2026: 1.507 nota, total Rp 25.117.600, modal Rp 21.483.265, laba kotor Rp 3.634.335. Laporan aslinya berupa cetakan PDF tanpa lapisan teks yang diekstrak sekali menjadi CSV dan dicocokkan dengan baris TOTAL. Tidak memuat item per nota, jam, atau metode bayar.
- `master_barang_vinjimart_2026-11-16.csv` — ekspor data barang 16 November 2026: 2.421 barang, termasuk harga beli/jual dan stok.

Kolom `kasir` sudah dianonimkan: dua akun kasir ditulis `Kasir` dan akun admin ditulis `Admin`.

Data sintetis dibangkitkan dengan izin dosen mengikuti pola Oktober 2026 (lihat `data/sintetis/laporan_validasi.txt` dan Milestone 3 bagian 4.4.3.3). Data ini hanya untuk menunjukkan kemampuan analisis tren, bukan kondisi toko yang sebenarnya.

## Arsip

Folder `arsip/` menyimpan riwayat pengerjaan, dengan nomor folder sesuai urutan kerja kelompok. Objek awalnya Harisna Optical Pariaman, tetapi ditolak dosen karena toko masih mencatat dengan tulisan tangan dan belum memakai POS.

| Folder | Isi |
|---|---|
| `02 Draft Kelompok` | Draf awal Milestone 1–2 (Harisna Optical) |
| `03 Data` | Data sintetis 5.000 transaksi Harisna Optical |
| `06 Hasil Revisi` | Revisi pertama Milestone 1–2 |
| `07 Dari Sheva` | Versi Sheva, generator data sintetis (`generate_data_revisi.py`), data hasilnya, dan laporan validasi |
| `08 Revisi Final` | Revisi final versi Harisna Optical |
| `09 Siap Kumpul` | Versi Harisna Optical yang siap dikumpulkan (docx + pdf) |
| `10 Sheva Finalisasi` | Scan Milestone 2 yang sudah ditandatangani |
| `11 Dari Lutfi` | Draf Milestone 1 setelah objek diganti ke Vinji Mart |

Catatan untuk versi publik:

- Di Milestone 1 versi Harisna Optical, inisial pasien pada tabel sampel transaksi diganti menjadi `Pasien 01`–`Pasien 15`.
- Tidak ikut diunggah:
  - data asli Harisna Optical, karena berisi data pasien;
  - laporan mentah DiaTa Kasir (pdf dan xls), karena berisi nama kasir;
  - scan Milestone 1 yang sudah ditandatangani, karena tabel pasiennya berupa gambar;
  - slide kuliah dan template dosen;
  - buku referensi, karena dilindungi hak cipta.

## Membangun ulang dokumen

Untuk pdf dan pembaruan daftar isi perlu Microsoft Word di Windows. Milestone 3 membaca `data/staging`, jadi jalankan `etl/run_etl.py` lebih dulu.

```bash
bash scripts/build.sh      # hasil di out/
```

Catatan: `docs/Milestone-3-Design.*` adalah versi final yang direvisi kelompok di Google Docs (27 November 2026, 21 halaman), termasuk wireframe dashboard (Gambar 4.6). `m3.py` menghasilkan draf sebelum revisi tersebut, jadi jangan menimpa berkas di `docs/` dengan hasil `build.sh`.

- `metrics.py` menghitung angka baseline (omzet, margin, dead stock, cost-benefit, ROI) dari `data/raw/`.
- `m1.py`, `m2.py`, `m3.py` menyusun isi Milestone 1–3 di atas template.
- `figs.py`, `figs_m3.py` menggambar diagram dan grafik.
- `finish.ps1` memperbarui daftar isi dan jumlah halaman lalu mengekspor pdf.

## Kelompok 8

| Nama | NIM |
|---|---|
| Luthfi Harisna Mufti (ketua) | 2411523019 |
| Mikail Samyth Habibillah | 2411523016 |
| Sheva Ramadhan | 2411523020 |
| Muhammad Shiddiq Maihendra | 2411523035 |

Dosen pengampu: Rahmatika Pratama Santi, M.T.
