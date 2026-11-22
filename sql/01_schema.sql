-- Data mart Vinji Mart: star schema dengan dua tabel fakta (fact constellation)
-- Fact_Penjualan_Nota      : grain satu nota penjualan
-- Fact_Persediaan_Snapshot : grain satu barang pada satu tanggal ekspor data barang
-- Dijalankan ulang setiap ETL (full refresh).

DROP SCHEMA IF EXISTS mart CASCADE;
CREATE SCHEMA mart;

CREATE TABLE mart.dim_tanggal (
    id_tanggal      INTEGER PRIMARY KEY,          -- yyyymmdd
    tanggal         DATE NOT NULL UNIQUE,
    hari            SMALLINT NOT NULL CHECK (hari BETWEEN 1 AND 7),   -- 1 = Senin
    nama_hari       VARCHAR(10) NOT NULL,
    tanggal_ke      SMALLINT NOT NULL,
    minggu_ke       SMALLINT NOT NULL CHECK (minggu_ke BETWEEN 1 AND 5),
    bulan           SMALLINT NOT NULL,
    nama_bulan      VARCHAR(10) NOT NULL,
    kuartal         SMALLINT NOT NULL,
    tahun           SMALLINT NOT NULL,
    tahun_bulan     CHAR(7) NOT NULL,             -- yyyy-mm
    is_akhir_pekan  BOOLEAN NOT NULL,
    hari_besar      VARCHAR(20)
);

CREATE TABLE mart.dim_kasir (
    id_kasir        SMALLINT PRIMARY KEY,
    peran           VARCHAR(10) NOT NULL UNIQUE   -- Kasir (gabungan dua akun) atau Admin
);

CREATE TABLE mart.dim_barang (
    id_barang       INTEGER PRIMARY KEY,
    kode_barang     VARCHAR(40) NOT NULL UNIQUE,
    nama_barang     VARCHAR(150) NOT NULL,
    kategori        VARCHAR(40) NOT NULL,
    kategori_sumber VARCHAR(10) NOT NULL CHECK (kategori_sumber IN ('manual', 'aturan', 'belum')),
    kategori_asal   VARCHAR(40),                  -- kategori dari DiaTa Kasir, untuk penelusuran
    satuan          VARCHAR(10) NOT NULL,
    tgl_terdaftar   DATE NOT NULL
);

CREATE TABLE mart.fact_penjualan_nota (
    no_nota         VARCHAR(11) PRIMARY KEY,
    id_tanggal      INTEGER NOT NULL REFERENCES mart.dim_tanggal (id_tanggal),
    id_kasir        SMALLINT NOT NULL REFERENCES mart.dim_kasir (id_kasir),
    modal           BIGINT NOT NULL,
    total           BIGINT NOT NULL,
    laba_kotor      BIGINT NOT NULL,              -- total - modal; negatif = nota rugi
    jumlah_nota     SMALLINT NOT NULL DEFAULT 1,
    sumber_data     VARCHAR(8) NOT NULL CHECK (sumber_data IN ('asli', 'sintetis')),
    CHECK (laba_kotor = total - modal)
);
CREATE INDEX ix_penjualan_tanggal ON mart.fact_penjualan_nota (id_tanggal);

CREATE TABLE mart.fact_persediaan_snapshot (
    id_barang            INTEGER NOT NULL REFERENCES mart.dim_barang (id_barang),
    id_tanggal_snapshot  INTEGER NOT NULL REFERENCES mart.dim_tanggal (id_tanggal),
    harga_beli           BIGINT NOT NULL,
    harga_jual           BIGINT NOT NULL,
    stok_awal            INTEGER NOT NULL,
    stok_terjual         INTEGER NOT NULL,
    stok_sisa            INTEGER NOT NULL,        -- nilai negatif dipertahankan
    stok_gudang          INTEGER NOT NULL,
    nilai_persediaan     BIGINT NOT NULL,         -- max(stok_sisa, 0) x harga_beli
    omzet_kumulatif      BIGINT NOT NULL,         -- harga_jual x stok_terjual (dasar Pareto)
    margin_persen        NUMERIC(7, 2),           -- (jual - beli) / jual x 100
    umur_hari            INTEGER NOT NULL,        -- tanggal snapshot - tgl_terdaftar
    flag_dead_stock      BOOLEAN NOT NULL,        -- terjual 0 dan umur >= 90 hari
    flag_harga_salah     BOOLEAN NOT NULL,        -- harga jual <= harga beli
    flag_stok_kritis     BOOLEAN NOT NULL,        -- 20% terlaris dan stok sisa <= 2
    flag_gudang_negatif  BOOLEAN NOT NULL,        -- stok gudang < 0
    PRIMARY KEY (id_barang, id_tanggal_snapshot)
);
