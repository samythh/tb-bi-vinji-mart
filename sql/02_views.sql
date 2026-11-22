-- View pendukung dashboard dan pengujian. Dibuat ulang setiap ETL setelah tabel dimuat.

-- Ringkasan penjualan per hari
CREATE VIEW mart.v_penjualan_harian AS
SELECT t.tanggal, t.nama_hari, t.minggu_ke, t.tahun_bulan, t.hari_besar, f.sumber_data,
       SUM(f.jumlah_nota) AS jumlah_nota,
       SUM(f.total)       AS omzet,
       SUM(f.modal)       AS modal,
       SUM(f.laba_kotor)  AS laba_kotor
FROM mart.fact_penjualan_nota f
JOIN mart.dim_tanggal t ON t.id_tanggal = f.id_tanggal
GROUP BY t.tanggal, t.nama_hari, t.minggu_ke, t.tahun_bulan, t.hari_besar, f.sumber_data;

-- Ringkasan penjualan per bulan dengan pertumbuhan MoM dan YoY
CREATE VIEW mart.v_penjualan_bulanan AS
WITH b AS (
    SELECT t.tahun, t.bulan, t.tahun_bulan,
           MIN(f.sumber_data)              AS sumber_data,
           COUNT(DISTINCT t.tanggal)       AS hari_transaksi,
           SUM(f.jumlah_nota)              AS jumlah_nota,
           SUM(f.total)                    AS omzet,
           SUM(f.laba_kotor)               AS laba_kotor
    FROM mart.fact_penjualan_nota f
    JOIN mart.dim_tanggal t ON t.id_tanggal = f.id_tanggal
    GROUP BY t.tahun, t.bulan, t.tahun_bulan
)
SELECT b.*,
       ROUND(b.laba_kotor * 100.0 / NULLIF(b.omzet, 0), 2)                  AS margin_persen,
       ROUND(b.omzet * 1.0 / NULLIF(b.jumlah_nota, 0), 0)                   AS aov,
       LAG(b.omzet) OVER (ORDER BY b.tahun, b.bulan)                        AS omzet_bulan_lalu,
       ROUND((b.omzet - LAG(b.omzet) OVER (ORDER BY b.tahun, b.bulan)) * 100.0
             / NULLIF(LAG(b.omzet) OVER (ORDER BY b.tahun, b.bulan), 0), 2)  AS mom_persen,
       p.omzet                                                              AS omzet_tahun_lalu,
       ROUND((b.omzet - p.omzet) * 100.0 / NULLIF(p.omzet, 0), 2)           AS yoy_persen
FROM b
LEFT JOIN b p ON p.tahun = b.tahun - 1 AND p.bulan = b.bulan;

-- KPI persediaan per tanggal snapshot
CREATE VIEW mart.v_kpi_persediaan AS
SELECT s.id_tanggal_snapshot,
       COUNT(*)                                                        AS jumlah_barang,
       SUM(s.nilai_persediaan)                                         AS nilai_persediaan,
       SUM(CASE WHEN s.flag_dead_stock THEN 1 ELSE 0 END)              AS jumlah_dead_stock,
       SUM(CASE WHEN s.flag_dead_stock THEN s.nilai_persediaan ELSE 0 END) AS modal_dead_stock,
       SUM(CASE WHEN s.flag_stok_kritis THEN 1 ELSE 0 END)             AS jumlah_stok_kritis,
       SUM(CASE WHEN s.flag_harga_salah THEN 1 ELSE 0 END)             AS jumlah_harga_salah,
       SUM(CASE WHEN s.flag_gudang_negatif THEN 1 ELSE 0 END)          AS jumlah_gudang_negatif,
       ROUND(SUM(CASE WHEN b.kategori_sumber <> 'belum' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2)
                                                                       AS kelengkapan_kategori_persen
FROM mart.fact_persediaan_snapshot s
JOIN mart.dim_barang b ON b.id_barang = s.id_barang
GROUP BY s.id_tanggal_snapshot;
