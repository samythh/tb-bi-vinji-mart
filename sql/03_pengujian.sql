-- Query pengujian data mart Vinji Mart.
-- Setiap blok diawali "-- Txx | deskripsi" dan menghasilkan satu nilai.
-- etl/uji_data.py menjalankan semua blok dan membandingkannya dengan nilai yang dihitung
-- langsung dari file sumber (baseline Milestone 2). Hasil yang sama dipakai untuk
-- memvalidasi angka pada dashboard Power BI.
--
-- Fakta persediaan bersifat semi-aditif (Kimball): stok dan nilai persediaan boleh dijumlahkan
-- antarbarang, tetapi tidak antartanggal snapshot. Karena itu T14-T21 selalu dibatasi pada
-- snapshot terbaru, sama seperti measure DAX [Snapshot Aktif] di dashboard.

-- T01 | Jumlah nota asli Oktober 2026
SELECT COUNT(*) FROM mart.fact_penjualan_nota WHERE sumber_data = 'asli';

-- T02 | Omzet Oktober 2026 (Rp)
SELECT SUM(f.total) FROM mart.fact_penjualan_nota f JOIN mart.dim_tanggal t USING (id_tanggal) WHERE t.tahun_bulan = '2026-10';

-- T03 | Modal Oktober 2026 (Rp)
SELECT SUM(f.modal) FROM mart.fact_penjualan_nota f JOIN mart.dim_tanggal t USING (id_tanggal) WHERE t.tahun_bulan = '2026-10';

-- T04 | Laba kotor Oktober 2026 (Rp)
SELECT SUM(f.laba_kotor) FROM mart.fact_penjualan_nota f JOIN mart.dim_tanggal t USING (id_tanggal) WHERE t.tahun_bulan = '2026-10';

-- T05 | Margin kotor Oktober 2026 (%)
SELECT ROUND(SUM(f.laba_kotor) * 100.0 / SUM(f.total), 2) FROM mart.fact_penjualan_nota f JOIN mart.dim_tanggal t USING (id_tanggal) WHERE t.tahun_bulan = '2026-10';

-- T06 | AOV Oktober 2026 (Rp)
SELECT ROUND(AVG(f.total), 2) FROM mart.fact_penjualan_nota f JOIN mart.dim_tanggal t USING (id_tanggal) WHERE t.tahun_bulan = '2026-10';

-- T07 | Jumlah nota rugi Oktober 2026
SELECT COUNT(*) FROM mart.fact_penjualan_nota f JOIN mart.dim_tanggal t USING (id_tanggal) WHERE t.tahun_bulan = '2026-10' AND f.laba_kotor < 0;

-- T08 | Jumlah nota akun Admin Oktober 2026
SELECT COUNT(*) FROM mart.fact_penjualan_nota f JOIN mart.dim_kasir k USING (id_kasir) JOIN mart.dim_tanggal t USING (id_tanggal) WHERE t.tahun_bulan = '2026-10' AND k.peran = 'Admin';

-- T09 | Jumlah nota tertinggi dalam satu hari, Oktober 2026
SELECT MAX(jumlah_nota) FROM mart.v_penjualan_harian WHERE tahun_bulan = '2026-10';

-- T10 | Jumlah nota sintetis
SELECT COUNT(*) FROM mart.fact_penjualan_nota WHERE sumber_data = 'sintetis';

-- T11 | Omzet data sintetis (Rp)
SELECT SUM(total) FROM mart.fact_penjualan_nota WHERE sumber_data = 'sintetis';

-- T12 | Omzet September 2026 (Rp)
SELECT omzet FROM mart.v_penjualan_bulanan WHERE tahun_bulan = '2026-09';

-- T13 | Growth MoM Oktober 2026 (%)
SELECT mom_persen FROM mart.v_penjualan_bulanan WHERE tahun_bulan = '2026-10';

-- T14 | Nilai persediaan snapshot terbaru, 16 November 2026 (Rp)
SELECT nilai_persediaan FROM mart.v_kpi_persediaan
WHERE id_tanggal_snapshot = (SELECT MAX(id_tanggal_snapshot) FROM mart.fact_persediaan_snapshot);

-- T15 | Days of Inventory (hari)
SELECT ROUND((SELECT nilai_persediaan FROM mart.v_kpi_persediaan WHERE id_tanggal_snapshot = (SELECT MAX(id_tanggal_snapshot) FROM mart.fact_persediaan_snapshot)) * 1.0
       / (SELECT SUM(f.modal) / COUNT(DISTINCT f.id_tanggal) FROM mart.fact_penjualan_nota f JOIN mart.dim_tanggal t USING (id_tanggal) WHERE t.tahun_bulan = '2026-10'), 2);

-- T16 | Jumlah dead stock
SELECT jumlah_dead_stock FROM mart.v_kpi_persediaan WHERE id_tanggal_snapshot = (SELECT MAX(id_tanggal_snapshot) FROM mart.fact_persediaan_snapshot);

-- T17 | Modal tertahan pada dead stock (Rp)
SELECT modal_dead_stock FROM mart.v_kpi_persediaan WHERE id_tanggal_snapshot = (SELECT MAX(id_tanggal_snapshot) FROM mart.fact_persediaan_snapshot);

-- T18 | Jumlah barang laris berstok kritis
SELECT jumlah_stok_kritis FROM mart.v_kpi_persediaan WHERE id_tanggal_snapshot = (SELECT MAX(id_tanggal_snapshot) FROM mart.fact_persediaan_snapshot);

-- T19 | Jumlah barang dengan harga jual <= harga beli
SELECT jumlah_harga_salah FROM mart.v_kpi_persediaan WHERE id_tanggal_snapshot = (SELECT MAX(id_tanggal_snapshot) FROM mart.fact_persediaan_snapshot);

-- T20 | Jumlah barang dengan stok gudang negatif
SELECT jumlah_gudang_negatif FROM mart.v_kpi_persediaan WHERE id_tanggal_snapshot = (SELECT MAX(id_tanggal_snapshot) FROM mart.fact_persediaan_snapshot);

-- T21 | Jumlah barang penyumbang 80% omzet kumulatif (Pareto)
WITH s AS (
    SELECT SUM(omzet_kumulatif) OVER (ORDER BY omzet_kumulatif DESC, id_barang ROWS UNBOUNDED PRECEDING) AS kum,
           SUM(omzet_kumulatif) OVER () AS tot
    FROM mart.fact_persediaan_snapshot
    WHERE id_tanggal_snapshot = (SELECT MAX(id_tanggal_snapshot) FROM mart.fact_persediaan_snapshot)
)
SELECT COUNT(*) FILTER (WHERE kum <= 0.8 * tot) + 1 FROM s;

-- T22 | Integritas: nota tanpa pasangan di dimensi tanggal atau kasir
SELECT COUNT(*) FROM mart.fact_penjualan_nota f
LEFT JOIN mart.dim_tanggal t USING (id_tanggal) LEFT JOIN mart.dim_kasir k USING (id_kasir)
WHERE t.id_tanggal IS NULL OR k.id_kasir IS NULL;

-- T23 | Integritas: baris dengan laba_kotor <> total - modal
SELECT COUNT(*) FROM mart.fact_penjualan_nota WHERE laba_kotor <> total - modal;

-- T24 | Integritas: nomor nota ganda
SELECT COUNT(*) - COUNT(DISTINCT no_nota) FROM mart.fact_penjualan_nota;
