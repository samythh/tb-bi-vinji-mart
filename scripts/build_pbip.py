"""Pembangun otomatis Power BI Project (.pbip) untuk Vinji Mart.

Menghasilkan:
  dashboard/VinjiMart_BI.pbip
  dashboard/VinjiMart_BI.SemanticModel/   (format TMDL, konektor PostgreSQL localhost:5433)
  dashboard/VinjiMart_BI.Report/          (format PBIR, 4 halaman sesuai Tabel 4.17 Milestone 3)

Jalankan:
  python scripts/build_pbip.py
"""
import json
import os
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dashboard"
NAME = "VinjiMart_BI"
MODEL_DIR = OUT / f"{NAME}.SemanticModel"
REPORT_DIR = OUT / f"{NAME}.Report"

# Deterministic UUID generator so builds are clean & reproducible
_NS = uuid.UUID("7f3c9d10-2026-4b1a-9e88-080808080808")


def uid(key: str) -> str:
    return str(uuid.uuid5(_NS, key))


def short_id(key: str) -> str:
    return uuid.uuid5(_NS, key).hex[:20]


def write_json(path: Path, obj: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.lstrip("\n"), encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. SEMANTIC MODEL (TMDL)
# ---------------------------------------------------------------------------
def build_semantic_model():
    write_json(
        MODEL_DIR / "definition.pbism",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
            "version": "4.2",
            "settings": {},
        },
    )

    def_dir = MODEL_DIR / "definition"
    tables_dir = def_dir / "tables"

    write_text(
        def_dir / "database.tmdl",
        """
database
\tcompatibilityLevel: 1567
""",
    )

    write_text(
        def_dir / "model.tmdl",
        """
model Model
\tculture: id-ID
\tdefaultPowerBIDataSourceVersion: powerBI_V3
\tsourceQueryCulture: en-US
\tdataAccessOptions
\t\tlegacyRedirects
\t\treturnErrorValuesAsNull

annotation PBI_QueryOrder = ["dim_tanggal","dim_kasir","dim_barang","fact_penjualan_nota","fact_persediaan_snapshot"]

annotation __PBI_TimeIntelligenceEnabled = 0

ref table dim_tanggal
ref table dim_kasir
ref table dim_barang
ref table fact_penjualan_nota
ref table fact_persediaan_snapshot
ref table _Measures
""",
    )

    # Relationships (star schema / fact constellation matching M3 Gambar 4.3)
    write_text(
        def_dir / "relationships.tmdl",
        f"""
relationship {uid('rel_fpj_tanggal')}
\tfromColumn: fact_penjualan_nota.id_tanggal
\ttoColumn: dim_tanggal.id_tanggal

relationship {uid('rel_fpj_kasir')}
\tfromColumn: fact_penjualan_nota.id_kasir
\ttoColumn: dim_kasir.id_kasir

relationship {uid('rel_fps_barang')}
\tfromColumn: fact_persediaan_snapshot.id_barang
\ttoColumn: dim_barang.id_barang

relationship {uid('rel_fps_tanggal')}
\tfromColumn: fact_persediaan_snapshot.id_tanggal_snapshot
\ttoColumn: dim_tanggal.id_tanggal
""",
    )

    # ---- dim_tanggal (Marked as Date Table: dataCategory: Time + isKey on tanggal)
    write_text(
        tables_dir / "dim_tanggal.tmdl",
        f"""
table dim_tanggal
\tlineageTag: {uid('tbl_dim_tanggal')}
\tdataCategory: Time

\tcolumn id_tanggal
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_dt_id')}
\t\tsummarizeBy: none
\t\tsourceColumn: id_tanggal

\tcolumn tanggal
\t\tdataType: dateTime
\t\tisKey
\t\tformatString: yyyy-mm-dd
\t\tlineageTag: {uid('col_dt_tgl')}
\t\tsummarizeBy: none
\t\tsourceColumn: tanggal

\tcolumn hari
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_dt_hari')}
\t\tsummarizeBy: none
\t\tsourceColumn: hari

\tcolumn nama_hari
\t\tdataType: string
\t\tlineageTag: {uid('col_dt_namahari')}
\t\tsummarizeBy: none
\t\tsourceColumn: nama_hari
\t\tsortByColumn: hari

\tcolumn tanggal_ke
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_dt_tglke')}
\t\tsummarizeBy: none
\t\tsourceColumn: tanggal_ke

\tcolumn minggu_ke
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_dt_minggu')}
\t\tsummarizeBy: none
\t\tsourceColumn: minggu_ke

\tcolumn bulan
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_dt_bulan')}
\t\tsummarizeBy: none
\t\tsourceColumn: bulan

\tcolumn nama_bulan
\t\tdataType: string
\t\tlineageTag: {uid('col_dt_namabulan')}
\t\tsummarizeBy: none
\t\tsourceColumn: nama_bulan
\t\tsortByColumn: bulan

\tcolumn kuartal
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_dt_kuartal')}
\t\tsummarizeBy: none
\t\tsourceColumn: kuartal

\tcolumn tahun
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_dt_tahun')}
\t\tsummarizeBy: none
\t\tsourceColumn: tahun

\tcolumn tahun_bulan
\t\tdataType: string
\t\tlineageTag: {uid('col_dt_thbln')}
\t\tsummarizeBy: none
\t\tsourceColumn: tahun_bulan

\tcolumn is_akhir_pekan
\t\tdataType: boolean
\t\tlineageTag: {uid('col_dt_wknd')}
\t\tsummarizeBy: none
\t\tsourceColumn: is_akhir_pekan

\tcolumn hari_besar
\t\tdataType: string
\t\tlineageTag: {uid('col_dt_hbesar')}
\t\tsummarizeBy: none
\t\tsourceColumn: hari_besar

\tpartition dim_tanggal = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = PostgreSQL.Database("localhost:5433", "vinjimart"),
\t\t\t\t    mart_dim_tanggal = Source{{[Schema="mart",Item="dim_tanggal"]}}[Data]
\t\t\t\tin
\t\t\t\t    mart_dim_tanggal
""",
    )

    # ---- dim_kasir
    write_text(
        tables_dir / "dim_kasir.tmdl",
        f"""
table dim_kasir
\tlineageTag: {uid('tbl_dim_kasir')}

\tcolumn id_kasir
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_dk_id')}
\t\tsummarizeBy: none
\t\tsourceColumn: id_kasir

\tcolumn peran
\t\tdataType: string
\t\tlineageTag: {uid('col_dk_peran')}
\t\tsummarizeBy: none
\t\tsourceColumn: peran

\tpartition dim_kasir = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = PostgreSQL.Database("localhost:5433", "vinjimart"),
\t\t\t\t    mart_dim_kasir = Source{{[Schema="mart",Item="dim_kasir"]}}[Data]
\t\t\t\tin
\t\t\t\t    mart_dim_kasir
""",
    )

    # ---- dim_barang
    write_text(
        tables_dir / "dim_barang.tmdl",
        f"""
table dim_barang
\tlineageTag: {uid('tbl_dim_barang')}

\tcolumn id_barang
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_db_id')}
\t\tsummarizeBy: none
\t\tsourceColumn: id_barang

\tcolumn kode_barang
\t\tdataType: string
\t\tlineageTag: {uid('col_db_kode')}
\t\tsummarizeBy: none
\t\tsourceColumn: kode_barang

\tcolumn nama_barang
\t\tdataType: string
\t\tlineageTag: {uid('col_db_nama')}
\t\tsummarizeBy: none
\t\tsourceColumn: nama_barang

\tcolumn kategori
\t\tdataType: string
\t\tlineageTag: {uid('col_db_kat')}
\t\tsummarizeBy: none
\t\tsourceColumn: kategori

\tcolumn kategori_sumber
\t\tdataType: string
\t\tlineageTag: {uid('col_db_katsrc')}
\t\tsummarizeBy: none
\t\tsourceColumn: kategori_sumber

\tcolumn kategori_asal
\t\tdataType: string
\t\tlineageTag: {uid('col_db_katasal')}
\t\tsummarizeBy: none
\t\tsourceColumn: kategori_asal

\t/// Peringkat omzet kumulatif (perkiraan) pada snapshot terbaru; sumbu X diagram Pareto.
\tcolumn peringkat_omzet =
\t\t\tVAR s = MAX(fact_persediaan_snapshot[id_tanggal_snapshot])
\t\t\tRETURN RANKX(ALL(dim_barang), CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s), , DESC, Skip)
\t\tdataType: int64
\t\tformatString: #,0
\t\tlineageTag: {uid('col_db_peringkat')}
\t\tsummarizeBy: none

\tcolumn satuan
\t\tdataType: string
\t\tlineageTag: {uid('col_db_satuan')}
\t\tsummarizeBy: none
\t\tsourceColumn: satuan

\tcolumn tgl_terdaftar
\t\tdataType: dateTime
\t\tformatString: yyyy-mm-dd
\t\tlineageTag: {uid('col_db_tgl')}
\t\tsummarizeBy: none
\t\tsourceColumn: tgl_terdaftar

\tpartition dim_barang = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = PostgreSQL.Database("localhost:5433", "vinjimart"),
\t\t\t\t    mart_dim_barang = Source{{[Schema="mart",Item="dim_barang"]}}[Data]
\t\t\t\tin
\t\t\t\t    mart_dim_barang
""",
    )

    # ---- fact_penjualan_nota (+ calculated bucket columns for Histogram Nilai Nota)
    write_text(
        tables_dir / "fact_penjualan_nota.tmdl",
        f"""
table fact_penjualan_nota
\tlineageTag: {uid('tbl_fact_penjualan')}

\tcolumn no_nota
\t\tdataType: string
\t\tlineageTag: {uid('col_fpj_nota')}
\t\tsummarizeBy: none
\t\tsourceColumn: no_nota

\tcolumn id_tanggal
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_fpj_idtgl')}
\t\tsummarizeBy: none
\t\tsourceColumn: id_tanggal

\tcolumn id_kasir
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_fpj_idkasir')}
\t\tsummarizeBy: none
\t\tsourceColumn: id_kasir

\tcolumn modal
\t\tdataType: int64
\t\tformatString: "Rp "#,0
\t\tlineageTag: {uid('col_fpj_modal')}
\t\tsummarizeBy: sum
\t\tsourceColumn: modal

\tcolumn total
\t\tdataType: int64
\t\tformatString: "Rp "#,0
\t\tlineageTag: {uid('col_fpj_total')}
\t\tsummarizeBy: sum
\t\tsourceColumn: total

\tcolumn laba_kotor
\t\tdataType: int64
\t\tformatString: "Rp "#,0
\t\tlineageTag: {uid('col_fpj_laba')}
\t\tsummarizeBy: sum
\t\tsourceColumn: laba_kotor

\tcolumn jumlah_nota
\t\tdataType: int64
\t\tformatString: #,0
\t\tlineageTag: {uid('col_fpj_jmlnota')}
\t\tsummarizeBy: sum
\t\tsourceColumn: jumlah_nota

\tcolumn sumber_data
\t\tdataType: string
\t\tlineageTag: {uid('col_fpj_sumber')}
\t\tsummarizeBy: none
\t\tsourceColumn: sumber_data

\tcolumn urutan_kelompok_nilai =
\t\t\tSWITCH(
\t\t\t    TRUE(),
\t\t\t    fact_penjualan_nota[total] <= 5000, 1,
\t\t\t    fact_penjualan_nota[total] <= 10000, 2,
\t\t\t    fact_penjualan_nota[total] <= 25000, 3,
\t\t\t    fact_penjualan_nota[total] <= 50000, 4,
\t\t\t    5
\t\t\t)
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_fpj_urut_bucket')}
\t\tsummarizeBy: none

\tcolumn kelompok_nilai_nota =
\t\t\tSWITCH(
\t\t\t    TRUE(),
\t\t\t    fact_penjualan_nota[total] <= 5000, "≤ 5 rb",
\t\t\t    fact_penjualan_nota[total] <= 10000, "5 sd 10 rb",
\t\t\t    fact_penjualan_nota[total] <= 25000, "10 sd 25 rb",
\t\t\t    fact_penjualan_nota[total] <= 50000, "25 sd 50 rb",
\t\t\t    "> 50 rb"
\t\t\t)
\t\tdataType: string
\t\tlineageTag: {uid('col_fpj_bucket')}
\t\tsummarizeBy: none
\t\tsortByColumn: urutan_kelompok_nilai

\tpartition fact_penjualan_nota = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = PostgreSQL.Database("localhost:5433", "vinjimart"),
\t\t\t\t    mart_fact_penjualan_nota = Source{{[Schema="mart",Item="fact_penjualan_nota"]}}[Data]
\t\t\t\tin
\t\t\t\t    mart_fact_penjualan_nota
""",
    )

    # ---- fact_persediaan_snapshot (+ calculated column tanggal_snapshot for clean Page 3 slicer)
    write_text(
        tables_dir / "fact_persediaan_snapshot.tmdl",
        f"""
table fact_persediaan_snapshot
\tlineageTag: {uid('tbl_fact_persediaan')}

\tcolumn id_barang
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_fps_idbrg')}
\t\tsummarizeBy: none
\t\tsourceColumn: id_barang

\tcolumn id_tanggal_snapshot
\t\tdataType: int64
\t\tformatString: 0
\t\tlineageTag: {uid('col_fps_idtgl')}
\t\tsummarizeBy: none
\t\tsourceColumn: id_tanggal_snapshot

\tcolumn harga_beli
\t\tdataType: int64
\t\tformatString: "Rp "#,0
\t\tlineageTag: {uid('col_fps_hbeli')}
\t\tsummarizeBy: none
\t\tsourceColumn: harga_beli

\tcolumn harga_jual
\t\tdataType: int64
\t\tformatString: "Rp "#,0
\t\tlineageTag: {uid('col_fps_hjual')}
\t\tsummarizeBy: none
\t\tsourceColumn: harga_jual

\tcolumn stok_awal
\t\tdataType: int64
\t\tformatString: #,0
\t\tlineageTag: {uid('col_fps_sawal')}
\t\tsummarizeBy: none
\t\tsourceColumn: stok_awal

\tcolumn stok_terjual
\t\tdataType: int64
\t\tformatString: #,0
\t\tlineageTag: {uid('col_fps_sterjual')}
\t\tsummarizeBy: none
\t\tsourceColumn: stok_terjual

\tcolumn stok_sisa
\t\tdataType: int64
\t\tformatString: #,0
\t\tlineageTag: {uid('col_fps_ssisa')}
\t\tsummarizeBy: none
\t\tsourceColumn: stok_sisa

\tcolumn stok_gudang
\t\tdataType: int64
\t\tformatString: #,0
\t\tlineageTag: {uid('col_fps_sgudang')}
\t\tsummarizeBy: none
\t\tsourceColumn: stok_gudang

\tcolumn nilai_persediaan
\t\tdataType: int64
\t\tformatString: "Rp "#,0
\t\tlineageTag: {uid('col_fps_nilai')}
\t\tsummarizeBy: none
\t\tsourceColumn: nilai_persediaan

\tcolumn omzet_kumulatif
\t\tdataType: int64
\t\tformatString: "Rp "#,0
\t\tlineageTag: {uid('col_fps_omzetkum')}
\t\tsummarizeBy: none
\t\tsourceColumn: omzet_kumulatif

\tcolumn margin_persen
\t\tdataType: double
\t\tformatString: 0.00"%"
\t\tlineageTag: {uid('col_fps_margin')}
\t\tsummarizeBy: none
\t\tsourceColumn: margin_persen

\tcolumn umur_hari
\t\tdataType: int64
\t\tformatString: #,0
\t\tlineageTag: {uid('col_fps_umur')}
\t\tsummarizeBy: none
\t\tsourceColumn: umur_hari

\tcolumn flag_dead_stock
\t\tdataType: boolean
\t\tlineageTag: {uid('col_fps_fdead')}
\t\tsummarizeBy: none
\t\tsourceColumn: flag_dead_stock

\tcolumn flag_harga_salah
\t\tdataType: boolean
\t\tlineageTag: {uid('col_fps_fharga')}
\t\tsummarizeBy: none
\t\tsourceColumn: flag_harga_salah

\tcolumn flag_stok_kritis
\t\tdataType: boolean
\t\tlineageTag: {uid('col_fps_fkritis')}
\t\tsummarizeBy: none
\t\tsourceColumn: flag_stok_kritis

\tcolumn flag_gudang_negatif
\t\tdataType: boolean
\t\tlineageTag: {uid('col_fps_fgudang')}
\t\tsummarizeBy: none
\t\tsourceColumn: flag_gudang_negatif

\tcolumn tanggal_snapshot = RELATED(dim_tanggal[tanggal])
\t\tdataType: dateTime
\t\tformatString: dd MMM yyyy
\t\tlineageTag: {uid('col_fps_tglsnap')}
\t\tsummarizeBy: none

\t/// TRUE untuk baris dari tanggal ekspor terbaru; dipakai sebagai filter tabel barang.
\tcolumn is_snapshot_terakhir = (fact_persediaan_snapshot[id_tanggal_snapshot] = MAX(fact_persediaan_snapshot[id_tanggal_snapshot]))
\t\tdataType: boolean
\t\tlineageTag: {uid('col_fps_snapakhir')}
\t\tsummarizeBy: none

\tpartition fact_persediaan_snapshot = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = PostgreSQL.Database("localhost:5433", "vinjimart"),
\t\t\t\t    mart_fact_persediaan_snapshot = Source{{[Schema="mart",Item="fact_persediaan_snapshot"]}}[Data]
\t\t\t\tin
\t\t\t\t    mart_fact_persediaan_snapshot
""",
    )

    # ---- _Measures table (ALL DAX measures aligned with M3 Tabel 4.17 & SQL 03_pengujian.sql)
    write_text(
        tables_dir / "_Measures.tmdl",
        f"""
table _Measures
\tlineageTag: {uid('tbl_measures')}

\tmeasure 'Total Omzet' = SUM(fact_penjualan_nota[total])
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_omzet')}

\tmeasure 'Total Modal' = SUM(fact_penjualan_nota[modal])
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_modal')}

\tmeasure 'Laba Kotor' = SUM(fact_penjualan_nota[laba_kotor])
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_laba')}

\tmeasure 'Margin %' = DIVIDE([Laba Kotor], [Total Omzet], 0)
\t\tformatString: 0.00%
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_margin')}

\tmeasure 'Jumlah Nota' = SUM(fact_penjualan_nota[jumlah_nota])
\t\tformatString: #,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_nota')}

\tmeasure AOV = DIVIDE([Total Omzet], [Jumlah Nota], 0)
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_aov')}

\tmeasure 'Nota per Hari' = DIVIDE([Jumlah Nota], DISTINCTCOUNT(fact_penjualan_nota[id_tanggal]), 0)
\t\tformatString: #,0.0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_notahari')}

\tmeasure 'Nota Tertinggi Harian' = MAXX(VALUES(dim_tanggal[tanggal]), [Jumlah Nota])
\t\tformatString: #,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_notamax')}

\tmeasure 'Jumlah Nota Rugi' = CALCULATE([Jumlah Nota], fact_penjualan_nota[laba_kotor] < 0)
\t\tformatString: #,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_notarugi')}

\tmeasure 'Omzet Bulan Lalu' =
\t\t\tVAR MaxTgl = CALCULATE(MAX(dim_tanggal[tanggal]), fact_penjualan_nota)
\t\t\tVAR AkhirBln = EOMONTH(MaxTgl, 0)
\t\t\tVAR AwalBln = DATE(YEAR(AkhirBln), MONTH(AkhirBln), 1)
\t\t\tRETURN
\t\t\t    CALCULATE(
\t\t\t        [Total Omzet],
\t\t\t        REMOVEFILTERS(fact_penjualan_nota[sumber_data]),
\t\t\t        DATEADD(DATESBETWEEN(dim_tanggal[tanggal], AwalBln, AkhirBln), -1, MONTH)
\t\t\t    )
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_omzet_lm')}

\tmeasure 'Growth MoM' =
\t\t\tVAR MaxTgl = CALCULATE(MAX(dim_tanggal[tanggal]), fact_penjualan_nota)
\t\t\tVAR AkhirBln = EOMONTH(MaxTgl, 0)
\t\t\tVAR AwalBln = DATE(YEAR(AkhirBln), MONTH(AkhirBln), 1)
\t\t\tVAR OmzetIni =
\t\t\t    CALCULATE(
\t\t\t        [Total Omzet],
\t\t\t        DATESBETWEEN(dim_tanggal[tanggal], AwalBln, AkhirBln)
\t\t\t    )
\t\t\tVAR OmzetLalu = [Omzet Bulan Lalu]
\t\t\tRETURN
\t\t\t    IF(NOT ISBLANK(OmzetLalu) && OmzetLalu > 0, DIVIDE(OmzetIni - OmzetLalu, OmzetLalu))
\t\tformatString: +0.00%;-0.00%;0.00%
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_mom')}

\tmeasure 'Omzet Tahun Lalu' =
\t\t\tVAR MaxTgl = CALCULATE(MAX(dim_tanggal[tanggal]), fact_penjualan_nota)
\t\t\tVAR AkhirBln = EOMONTH(MaxTgl, 0)
\t\t\tVAR AwalBln = DATE(YEAR(AkhirBln), MONTH(AkhirBln), 1)
\t\t\tRETURN
\t\t\t    CALCULATE(
\t\t\t        [Total Omzet],
\t\t\t        REMOVEFILTERS(fact_penjualan_nota[sumber_data]),
\t\t\t        SAMEPERIODLASTYEAR(DATESBETWEEN(dim_tanggal[tanggal], AwalBln, AkhirBln))
\t\t\t    )
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_omzet_ly')}

\tmeasure 'Growth YoY' =
\t\t\tVAR MaxTgl = CALCULATE(MAX(dim_tanggal[tanggal]), fact_penjualan_nota)
\t\t\tVAR AkhirBln = EOMONTH(MaxTgl, 0)
\t\t\tVAR AwalBln = DATE(YEAR(AkhirBln), MONTH(AkhirBln), 1)
\t\t\tVAR OmzetIni =
\t\t\t    CALCULATE(
\t\t\t        [Total Omzet],
\t\t\t        DATESBETWEEN(dim_tanggal[tanggal], AwalBln, AkhirBln)
\t\t\t    )
\t\t\tVAR OmzetLalu = [Omzet Tahun Lalu]
\t\t\tRETURN
\t\t\t    IF(NOT ISBLANK(OmzetLalu) && OmzetLalu > 0, DIVIDE(OmzetIni - OmzetLalu, OmzetLalu))
\t\tformatString: +0.00%;-0.00%;0.00%
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_yoy')}

\t/// Tanggal snapshot terbaru di dalam filter yang dipilih. Fakta persediaan bersifat semi-aditif
\t/// (Kimball): boleh dijumlahkan antarbarang, tidak boleh dijumlahkan antartanggal snapshot.
\tmeasure 'Snapshot Aktif' = CALCULATE(MAX(fact_persediaan_snapshot[id_tanggal_snapshot]), ALLSELECTED(fact_persediaan_snapshot))
\t\tformatString: 0
\t\tisHidden
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_snapaktif')}

\t/// Perkiraan: harga jual terbaru x stok terjual sejak barang terdaftar, bukan omzet dari nota.
\tmeasure 'Omzet Kumulatif' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tRETURN CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s)
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 02 Produk & Pareto
\t\tlineageTag: {uid('m_omzetkum')}

\tmeasure 'Omzet Top 10 Barang' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tVAR Peringkat =
\t\t\t    RANKX(
\t\t\t        ALLSELECTED(dim_barang[nama_barang]),
\t\t\t        CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s),
\t\t\t        ,
\t\t\t        DESC,
\t\t\t        Dense
\t\t\t    )
\t\t\tRETURN
\t\t\t    IF(Peringkat <= 10, [Omzet Kumulatif])
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 02 Produk & Pareto
\t\tlineageTag: {uid('m_top10')}

\tmeasure '% Kumulatif' =
\t\t\tVAR TotalOmzet = CALCULATE([Omzet Kumulatif], ALLSELECTED(dim_barang[nama_barang]))
\t\t\tVAR Kumulatif =
\t\t\t    CALCULATE(
\t\t\t        [Omzet Kumulatif],
\t\t\t        WINDOW(
\t\t\t            1, ABS,
\t\t\t            0, REL,
\t\t\t            ALLSELECTED(dim_barang[nama_barang]),
\t\t\t            ORDERBY([Omzet Kumulatif], DESC, dim_barang[nama_barang], ASC)
\t\t\t        )
\t\t\t    )
\t\t\tRETURN
\t\t\t    IF(NOT ISBLANK([Omzet Kumulatif]) && TotalOmzet > 0, DIVIDE(Kumulatif, TotalOmzet))
\t\tformatString: 0.0%
\t\tdisplayFolder: 02 Produk & Pareto
\t\tlineageTag: {uid('m_pctkum')}

\tmeasure '% Kumulatif Peringkat' =
\t\t\tVAR r = MAX(dim_barang[peringkat_omzet])
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tVAR Total = CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s, ALLSELECTED(dim_barang))
\t\t\tVAR Kum = CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s, ALLSELECTED(dim_barang), dim_barang[peringkat_omzet] <= r)
\t\t\tRETURN IF(NOT ISBLANK([Omzet Kumulatif]), DIVIDE(Kum, Total))
\t\tformatString: 0.0%
\t\tdisplayFolder: 02 Produk & Pareto
\t\tlineageTag: {uid('m_pctkum_rank')}

\tmeasure 'Jumlah Barang Pareto 80%' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tVAR TabelBarang =
\t\t\t    ADDCOLUMNS(
\t\t\t        VALUES(dim_barang[id_barang]),
\t\t\t        "@Omzet", CALCULATE(SUM(fact_persediaan_snapshot[omzet_kumulatif]), fact_persediaan_snapshot[id_tanggal_snapshot] = s)
\t\t\t    )
\t\t\tVAR TotalOmzet = SUMX(TabelBarang, [@Omzet])
\t\t\tVAR DiBawah80 =
\t\t\t    COUNTROWS(
\t\t\t        FILTER(
\t\t\t            TabelBarang,
\t\t\t            VAR CurOmz = [@Omzet]
\t\t\t            VAR CurId = dim_barang[id_barang]
\t\t\t            VAR Kum =
\t\t\t                SUMX(
\t\t\t                    FILTER(
\t\t\t                        TabelBarang,
\t\t\t                        [@Omzet] > CurOmz
\t\t\t                            || ([@Omzet] = CurOmz && dim_barang[id_barang] <= CurId)
\t\t\t                    ),
\t\t\t                    [@Omzet]
\t\t\t                )
\t\t\t            RETURN Kum <= 0.8 * TotalOmzet
\t\t\t        )
\t\t\t    )
\t\t\tRETURN
\t\t\t    IF(TotalOmzet > 0, MIN(DiBawah80 + 1, COUNTROWS(TabelBarang)), 0)
\t\tformatString: #,0
\t\tdisplayFolder: 02 Produk & Pareto
\t\tlineageTag: {uid('m_pareto80')}

\tmeasure 'Porsi Barang Pareto 80%' = DIVIDE([Jumlah Barang Pareto 80%], [Total Barang], 0)
\t\tformatString: 0.0%
\t\tdisplayFolder: 02 Produk & Pareto
\t\tlineageTag: {uid('m_pareto80_pct')}

\tmeasure 'Nilai Persediaan' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tRETURN CALCULATE(SUM(fact_persediaan_snapshot[nilai_persediaan]), fact_persediaan_snapshot[id_tanggal_snapshot] = s)
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_persediaan')}

\tmeasure 'HPP Harian Asli' =
\t\t\tCALCULATE(
\t\t\t    DIVIDE(
\t\t\t        SUM(fact_penjualan_nota[modal]),
\t\t\t        DISTINCTCOUNT(fact_penjualan_nota[id_tanggal])
\t\t\t    ),
\t\t\t    REMOVEFILTERS(dim_tanggal),
\t\t\t    fact_penjualan_nota[sumber_data] = "asli"
\t\t\t)
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_hpphari')}

\t/// DOI hanya bermakna untuk seluruh toko: laporan penjualan tidak memuat barang per nota,
\t/// sehingga modal harian per kategori tidak dapat dihitung. Filter barang diabaikan.
\tmeasure 'Days of Inventory' = DIVIDE(CALCULATE([Nilai Persediaan], REMOVEFILTERS(dim_barang)), [HPP Harian Asli], 0)
\t\tformatString: #,0.00" hari"
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_doi')}

\tmeasure 'Jumlah Dead Stock' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tRETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_dead_stock] = TRUE())
\t\tformatString: #,0
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_dead_cnt')}

\tmeasure 'Modal Dead Stock' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tRETURN CALCULATE(SUM(fact_persediaan_snapshot[nilai_persediaan]), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_dead_stock] = TRUE())
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_dead_modal')}

\tmeasure 'Jumlah Stok Kritis' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tRETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_stok_kritis] = TRUE())
\t\tformatString: #,0
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_kritis_cnt')}

\tmeasure 'Total Barang' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tRETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s)
\t\tformatString: #,0
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_total_brg')}

\tmeasure 'Barang Margin <= 0' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tRETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_harga_salah] = TRUE())
\t\tformatString: #,0
\t\tdisplayFolder: 04 Kualitas & Harga
\t\tlineageTag: {uid('m_harga_salah')}

\tmeasure 'Kelengkapan Kategori %' =
\t\t\tDIVIDE(
\t\t\t    CALCULATE(COUNTROWS(dim_barang), dim_barang[kategori_sumber] <> "belum"),
\t\t\t    COUNTROWS(dim_barang),
\t\t\t    0
\t\t\t)
\t\tformatString: 0.0%
\t\tdisplayFolder: 04 Kualitas & Harga
\t\tlineageTag: {uid('m_kelengkapan')}

\tmeasure 'Batas Min Gauge' = 0
\t\tformatString: 0%
\t\tdisplayFolder: 04 Kualitas & Harga
\t\tlineageTag: {uid('m_gmin')}

\tmeasure 'Batas Maks Gauge' = 1
\t\tformatString: 0%
\t\tdisplayFolder: 04 Kualitas & Harga
\t\tlineageTag: {uid('m_gmax')}

\tmeasure 'Target Kelengkapan' = 1
\t\tformatString: 0%
\t\tdisplayFolder: 04 Kualitas & Harga
\t\tlineageTag: {uid('m_gtarget')}

\tmeasure 'Stok Gudang Negatif' =
\t\t\tVAR s = [Snapshot Aktif]
\t\t\tRETURN CALCULATE(COUNTROWS(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot] = s, fact_persediaan_snapshot[flag_gudang_negatif] = TRUE())
\t\tformatString: #,0
\t\tdisplayFolder: 04 Kualitas & Harga
\t\tlineageTag: {uid('m_gudang_neg')}

\t/// Bulan aktif = bulan transaksi terakhir pada pilihan slicer (tanpa pilihan: bulan terakhir data).
\t/// Filter baris visual (hari, minggu ke-, kelompok nilai) diabaikan saat mencari bulan aktif.
\tmeasure 'Bulan Aktif' =
\t\t\tVAR MaxId = CALCULATE(MAX(fact_penjualan_nota[id_tanggal]), ALLSELECTED(dim_tanggal), ALLSELECTED(fact_penjualan_nota))
\t\t\tRETURN LOOKUPVALUE(dim_tanggal[tahun_bulan], dim_tanggal[id_tanggal], MaxId)
\t\tisHidden
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_bulan_aktif')}

\tmeasure 'Omzet Bulan Aktif' = VAR b = [Bulan Aktif] RETURN CALCULATE([Total Omzet], dim_tanggal[tahun_bulan] = b)
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_omzet_ba')}

\tmeasure 'Laba Kotor Bulan Aktif' = VAR b = [Bulan Aktif] RETURN CALCULATE([Laba Kotor], dim_tanggal[tahun_bulan] = b)
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_laba_ba')}

\tmeasure 'Margin Bulan Aktif' = DIVIDE([Laba Kotor Bulan Aktif], [Omzet Bulan Aktif])
\t\tformatString: 0.00%
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_margin_ba')}

\tmeasure 'Nota Bulan Aktif' = VAR b = [Bulan Aktif] RETURN CALCULATE([Jumlah Nota], dim_tanggal[tahun_bulan] = b)
\t\tformatString: #,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_nota_ba')}

\tmeasure 'AOV Bulan Aktif' = DIVIDE([Omzet Bulan Aktif], [Nota Bulan Aktif])
\t\tformatString: "Rp "#,0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_aov_ba')}

\tmeasure 'Nota per Hari Bulan Aktif' = VAR b = [Bulan Aktif] RETURN CALCULATE([Nota per Hari], dim_tanggal[tahun_bulan] = b)
\t\tformatString: #,0.0
\t\tdisplayFolder: 01 Penjualan
\t\tlineageTag: {uid('m_notahari_ba')}

\tmeasure '% Omzet Kategori' = DIVIDE([Omzet Kumulatif], CALCULATE([Omzet Kumulatif], ALLSELECTED(dim_barang)))
\t\tformatString: 0.0%
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_pct_omzet_kat')}

\tmeasure '% Modal Kategori' = DIVIDE([Nilai Persediaan], CALCULATE([Nilai Persediaan], ALLSELECTED(dim_barang)))
\t\tformatString: 0.0%
\t\tdisplayFolder: 03 Persediaan
\t\tlineageTag: {uid('m_pct_modal_kat')}

\tmeasure 'Periode KPI' =
\t\t\tVAR b = [Bulan Aktif]
\t\t\tVAR MaxId = CALCULATE(MAX(fact_penjualan_nota[id_tanggal]), ALLSELECTED(dim_tanggal), ALLSELECTED(fact_penjualan_nota))
\t\t\tVAR tgl = LOOKUPVALUE(dim_tanggal[tanggal], dim_tanggal[id_tanggal], MaxId)
\t\t\tVAR sumberIni = CALCULATE(IF(DISTINCTCOUNT(fact_penjualan_nota[sumber_data]) > 1, "asli dan sintetis", MAX(fact_penjualan_nota[sumber_data])), dim_tanggal[tahun_bulan] = b)
\t\t\tVAR bLalu = IF(ISBLANK(tgl), BLANK(), FORMAT(EDATE(tgl, -1), "yyyy-mm"))
\t\t\tVAR bTahunLalu = IF(ISBLANK(tgl), BLANK(), FORMAT(EDATE(tgl, -12), "yyyy-mm"))
\t\t\tVAR sumberBanding = CALCULATE(MAX(fact_penjualan_nota[sumber_data]), REMOVEFILTERS(fact_penjualan_nota[sumber_data]), REMOVEFILTERS(dim_tanggal), dim_tanggal[tahun_bulan] = bLalu || dim_tanggal[tahun_bulan] = bTahunLalu)
\t\t\tRETURN IF(ISBLANK(tgl), "Bulan aktif: tidak ada transaksi pada pilihan ini",
\t\t\t    "Bulan aktif: " & FORMAT(tgl, "mmmm yyyy") & " (data " & sumberIni & "). Pembanding Growth: data " & sumberBanding & ".")
\t\tdisplayFolder: 05 Teks Tampilan
\t\tlineageTag: {uid('m_periode_kpi')}

\tmeasure 'Info Data' =
\t\t\tVAR d1 = MAXX(ALL(fact_penjualan_nota), fact_penjualan_nota[id_tanggal])
\t\t\tVAR d2 = MAXX(ALL(fact_persediaan_snapshot), fact_persediaan_snapshot[id_tanggal_snapshot])
\t\t\tVAR t1 = DATE(INT(d1 / 10000), MOD(INT(d1 / 100), 100), MOD(d1, 100))
\t\t\tVAR t2 = DATE(INT(d2 / 10000), MOD(INT(d2 / 100), 100), MOD(d2, 100))
\t\t\tRETURN "Penjualan sampai " & FORMAT(t1, "d mmmm yyyy") & "  |  Stok per " & FORMAT(t2, "d mmmm yyyy")
\t\tdisplayFolder: 05 Teks Tampilan
\t\tlineageTag: {uid('m_info_data')}

\tmeasure 'Status Omzet' =
\t\t\tVAR v = [Omzet Bulan Aktif]
\t\t\tRETURN IF(ISBLANK(v), BLANK(), "Target Rp 27,6 juta: " & FORMAT(DIVIDE(v, 27600000), "0.0%") & " tercapai")
\t\tdisplayFolder: 05 Teks Tampilan
\t\tlineageTag: {uid('m_st_omzet')}

\tmeasure 'Status Margin' =
\t\t\tVAR v = [Margin Bulan Aktif]
\t\t\tRETURN IF(ISBLANK(v), BLANK(), IF(v >= 0.15, "Target minimal 15%: tercapai", "Target minimal 15%: kurang " & FORMAT((0.15 - v) * 100, "0.00") & " poin"))
\t\tdisplayFolder: 05 Teks Tampilan
\t\tlineageTag: {uid('m_st_margin')}

\tmeasure 'Status DOI' =
\t\t\tVAR v = [Days of Inventory]
\t\t\tRETURN IF(ISBLANK(v), BLANK(), IF(v <= 60, "Target maksimal 60 hari: tercapai", "Target maksimal 60 hari: lebih " & FORMAT(v - 60, "0") & " hari"))
\t\tdisplayFolder: 05 Teks Tampilan
\t\tlineageTag: {uid('m_st_doi')}

\tmeasure 'Status Dead Stock' =
\t\t\tIF(ISCROSSFILTERED(dim_barang), "Target berlaku untuk seluruh toko",
\t\t\t    IF([Jumlah Dead Stock] <= 80, "Target turun 50% (maks. 80): tercapai", "Target turun 50%: maksimal 80 barang"))
\t\tdisplayFolder: 05 Teks Tampilan
\t\tlineageTag: {uid('m_st_dead')}

\tmeasure 'Status Stok Kritis' = "Target: mendekati 0 barang"
\t\tdisplayFolder: 05 Teks Tampilan
\t\tlineageTag: {uid('m_st_kritis')}

\tmeasure 'Status Harga' = "Target: 0 barang, perbaiki harga di DiaTa Kasir"
\t\tdisplayFolder: 05 Teks Tampilan
\t\tlineageTag: {uid('m_st_harga')}

\tmeasure 'Status Gudang' = "Target: 0 barang setelah barang masuk dicatat"
\t\tdisplayFolder: 05 Teks Tampilan
\t\tlineageTag: {uid('m_st_gudang')}

\tcolumn _Dummy
\t\tdataType: int64
\t\tisHidden
\t\tlineageTag: {uid('col_m_dummy')}
\t\tsummarizeBy: none
\t\tsourceColumn: _Dummy

\tpartition _Measures = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = #table(type table [_Dummy = Int64.Type], {{}})
\t\t\t\tin
\t\t\t\t    Source
""",
    )


# ---------------------------------------------------------------------------
# 2. REPORT HELPERS (PBIR)
# ---------------------------------------------------------------------------
def lit(val: str) -> dict:
    return {"expr": {"Literal": {"Value": val}}}


def solid(hex_color: str) -> dict:
    return {"solid": {"color": lit(f"'{hex_color}'")}}


def col_field(entity: str, prop: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def meas_field(entity: str, prop: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def col_proj(entity: str, prop: str, display: str | None = None) -> dict:
    p = {
        "field": col_field(entity, prop),
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display:
        p["displayName"] = display
    return p


def meas_proj(entity: str, prop: str, display: str | None = None) -> dict:
    p = {
        "field": meas_field(entity, prop),
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display:
        p["displayName"] = display
    return p


def card_container_style(title: str | None = None, accent_border: str = "#E2E8F0", bg: str = "#FFFFFF") -> dict:
    vco = {
        "background": [{"properties": {"show": lit("true"), "color": solid(bg), "transparency": lit("0D")}}],
        "border": [
            {
                "properties": {
                    "show": lit("true"),
                    "color": solid(accent_border),
                    "radius": lit("8D"),
                }
            }
        ],
        "dropShadow": [{"properties": {"show": lit("false")}}],
    }
    if title is not None:
        vco["title"] = [
            {
                "properties": {
                    "show": lit("true"),
                    "text": lit(f"'{title}'"),
                    "fontColor": solid("#0F2942"),
                    "fontSize": lit("11D"),
                    "bold": lit("true"),
                    "fontFamily": lit("'Segoe UI'"),
                }
            }
        ]
    else:
        vco["title"] = [{"properties": {"show": lit("false")}}]
    return vco


def bool_true_filter(name_key: str, entity: str, prop: str) -> dict:
    return {
        "filters": [
            {
                "name": short_id(f"flt_{name_key}"),
                "field": col_field(entity, prop),
                "type": "Categorical",
                "filter": {
                    "Version": 2,
                    "From": [{"Name": "f", "Entity": entity, "Type": 0}],
                    "Where": [
                        {
                            "Condition": {
                                "In": {
                                    "Expressions": [
                                        {
                                            "Column": {
                                                "Expression": {"SourceRef": {"Source": "f"}},
                                                "Property": prop,
                                            }
                                        }
                                    ],
                                    "Values": [[{"Literal": {"Value": "true"}}]],
                                }
                            }
                        }
                    ],
                },
            }
        ]
    }


def make_textbox(vkey: str, x, y, w, h, z, title_text: str, subtitle_text: str = "",
                 bg: str = "#0F2942", title_color: str = "#FFFFFF", sub_color: str = "#CBD5E1",
                 title_size: str = "15pt", sub_size: str = "8.5pt", border: bool = False) -> dict:
    paragraphs = [
        {
            "textRuns": [
                {
                    "value": title_text,
                    "textStyle": {
                        "fontFamily": "Segoe UI",
                        "fontSize": title_size,
                        "fontWeight": "bold",
                        "color": title_color,
                    },
                }
            ]
        }
    ]
    if subtitle_text:
        paragraphs.append(
            {
                "textRuns": [
                    {
                        "value": subtitle_text,
                        "textStyle": {
                            "fontFamily": "Segoe UI",
                            "fontSize": sub_size,
                            "color": sub_color,
                        },
                    }
                ]
            }
        )
    vco = {
        "background": [{"properties": {"show": lit("true"), "color": solid(bg), "transparency": lit("0D")}}],
        "border": [
            {
                "properties": {
                    "show": lit("true" if border else "false"),
                    "color": solid("#CBD5E1"),
                    "radius": lit("8D" if border else "0D"),
                }
            }
        ],
    }
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json",
        "name": short_id(vkey),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]},
            "visualContainerObjects": vco,
        },
    }


def make_slicer(vkey: str, x, y, w, h, z, entity: str, prop: str, header_text: str, mode: str = "Dropdown") -> dict:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json",
        "name": short_id(vkey),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [col_proj(entity, prop)]}}},
            "objects": {
                "data": [{"properties": {"mode": lit(f"'{mode}'")}}],
                "header": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "text": lit(f"'{header_text}'"),
                            "fontColor": solid("#334155"),
                            "textSize": lit("9D"),
                        }
                    }
                ],
            },
            "visualContainerObjects": card_container_style(title=None, accent_border="#CBD5E1"),
        },
    }


def make_kpi_card(vkey: str, x, y, w, h, z, measure_name: str, label: str, value_color: str = "#0F2942",
                  accent_border: str = "#CBD5E1", font_size: int = 20) -> dict:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json",
        "name": short_id(vkey),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [meas_proj("_Measures", measure_name, display=label)]}}},
            "objects": {
                "labels": [
                    {
                        "properties": {
                            "color": solid(value_color),
                            "fontSize": lit(f"{font_size}D"),
                            "labelDisplayUnits": lit("1D"),
                        }
                    }
                ],
                "categoryLabels": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "color": solid("#475569"),
                            "fontSize": lit("9.5D"),
                        }
                    }
                ],
            },
            "visualContainerObjects": card_container_style(title=None, accent_border=accent_border),
        },
    }


def make_text_card(vkey: str, x, y, w, h, z, measure_name: str, font_size: float = 9, color: str = "#334155",
                   title: str | None = None, bg: str = "#FFFFFF", border: str = "#CBD5E1",
                   transparent: bool = False) -> dict:
    """Kartu berisi measure teks (periode, target, info data) tanpa label kategori."""
    vco = card_container_style(title=title, accent_border=border, bg=bg)
    if transparent:
        vco["background"] = [{"properties": {"show": lit("false")}}]
        vco["border"] = [{"properties": {"show": lit("false")}}]
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json",
        "name": short_id(vkey),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [meas_proj("_Measures", measure_name)]}}},
            "objects": {
                "labels": [{"properties": {"color": solid(color), "fontSize": lit(f"{font_size}D")}}],
                "categoryLabels": [{"properties": {"show": lit("false")}}],
                "wordWrap": [{"properties": {"show": lit("true")}}],
            },
            "visualContainerObjects": vco,
        },
    }


def make_visual(vkey: str, x, y, w, h, z, vtype: str, query_state: dict, title: str,
                sort: list | None = None, objects: dict | None = None,
                filter_config: dict | None = None) -> dict:
    query = {"queryState": query_state}
    if sort:
        query["sortDefinition"] = {"sort": sort, "isDefaultSort": False}
    vis = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json",
        "name": short_id(vkey),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": vtype,
            "query": query,
            "objects": objects or {},
            "visualContainerObjects": card_container_style(title=title),
        },
    }
    if filter_config:
        vis["filterConfig"] = filter_config
    return vis


def write_page(page_key: str, display_name: str, visuals: list[dict]) -> str:
    pid = short_id(f"page_{page_key}")
    pdir = REPORT_DIR / "definition" / "pages" / pid
    write_json(
        pdir / "page.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": pid,
            "displayName": display_name,
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
            "objects": {
                "background": [
                    {
                        "properties": {
                            "color": solid("#F4F6F9"),
                            "transparency": lit("0D"),
                        }
                    }
                ]
            },
        },
    )
    for vis in visuals:
        write_json(pdir / "visuals" / vis["name"] / "visual.json", vis)
    return pid


# ---------------------------------------------------------------------------
# 3. BUILD 4 REPORT PAGES (100% ALIGNED WITH MILESTONE 3 TABEL 4.17)
# ---------------------------------------------------------------------------
def build_report():
    write_json(
        REPORT_DIR / "definition.pbir",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}},
        },
    )

    write_json(
        REPORT_DIR / "definition" / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )

    # Custom executive theme
    theme = {
        "name": "VinjiMartTheme",
        "dataColors": [
            "#1E6091",
            "#2A9D8F",
            "#E76F51",
            "#E9C46A",
            "#264653",
            "#457B9D",
            "#F4A261",
            "#6D597A",
        ],
        "background": "#FFFFFF",
        "foreground": "#0F2942",
        "tableAccent": "#1E6091",
        "textClasses": {
            "callout": {"fontFace": "Segoe UI", "fontSize": 22, "color": "#0F2942"},
            "title": {"fontFace": "Segoe UI", "fontSize": 11, "color": "#0F2942"},
            "header": {"fontFace": "Segoe UI", "fontSize": 10, "color": "#1E293B"},
            "label": {"fontFace": "Segoe UI", "fontSize": 9, "color": "#475569"},
        },
    }
    write_json(REPORT_DIR / "StaticResources" / "RegisteredResources" / "VinjiMartTheme.json", theme)

    write_json(
        REPORT_DIR / "definition" / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.0.0/schema.json",
            "themeCollection": {
                "baseTheme": {
                    "name": "CY26SU10",
                    "reportVersionAtImport": {"visual": "2.0.0", "report": "3.0.0", "page": "2.0.0"},
                    "type": "SharedResources",
                },
                "customTheme": {
                    "name": "VinjiMartTheme.json",
                    "reportVersionAtImport": {"visual": "2.0.0", "report": "3.0.0", "page": "2.0.0"},
                    "type": "RegisteredResources",
                },
            },
            "resourcePackages": [
                {
                    "name": "SharedResources",
                    "type": "SharedResources",
                    "items": [{"name": "CY26SU10", "path": "BaseThemes/CY26SU10.json", "type": "BaseTheme"}],
                },
                {
                    "name": "RegisteredResources",
                    "type": "RegisteredResources",
                    "items": [{"name": "VinjiMartTheme.json", "path": "VinjiMartTheme.json", "type": "CustomTheme"}],
                },
            ],
        },
    )

    # Catatan desain (revisi audit 29 November 2026):
    # - halaman 1 menampilkan "bulan aktif" (bulan terakhir pada pilihan slicer) pada kartu KPI dan grafik pola,
    #   sehingga periode kartu tidak bercampur; grafik tren tetap menampilkan seluruh bulan;
    # - target Milestone 2 ditampilkan di bawah kartu; tanggal data tampil di setiap header;
    # - stok kritis dipindah ke halaman 2 karena kasir boleh melihatnya (tanpa modal, Tabel 10 Milestone 1);
    # - halaman 3 menampilkan porsi modal dibanding porsi omzet per kategori dan peringatan akurasi stok;
    # - judul tanpa huruf kapital semua dan tanpa tanda pisah.
    def header(key, judul, sub):
        return [
            make_textbox(f"{key}_hdr", 0, 0, 1280, 52, 0, judul, sub),
            make_text_card(f"{key}_info", 860, 12, 410, 30, 30, "Info Data", font_size=9, color="#E2E8F0", transparent=True),
        ]

    # =================== HALAMAN 1: RINGKASAN PENJUALAN ===================
    kartu1 = [
        ("omzet", "Omzet Bulan Aktif", "Omzet", "#0F2942"),
        ("laba", "Laba Kotor Bulan Aktif", "Laba Kotor", "#166534"),
        ("margin", "Margin Bulan Aktif", "Margin Kotor", "#1E6091"),
        ("nota", "Nota Bulan Aktif", "Jumlah Nota", "#0F2942"),
        ("aov", "AOV Bulan Aktif", "Rata-rata Nilai Nota", "#1E6091"),
        ("mom", "Growth MoM", "Growth MoM", "#0F766E"),
        ("yoy", "Growth YoY", "Growth YoY", "#0F766E"),
    ]
    p1_visuals = header("p1", "Vinji Mart | Ringkasan Penjualan",
                        "Omzet, laba, margin, jumlah nota, dan pola belanja pelanggan") + [
        make_slicer("p1_slc_bln", 16, 60, 250, 56, 1, "dim_tanggal", "tahun_bulan", "Tahun-Bulan"),
        make_slicer("p1_slc_src", 278, 60, 230, 56, 2, "fact_penjualan_nota", "sumber_data", "Sumber Data"),
        make_slicer("p1_slc_peran", 520, 60, 210, 56, 3, "dim_kasir", "peran", "Peran Kasir"),
        make_text_card("p1_periode", 742, 60, 522, 56, 4, "Periode KPI", font_size=9.5, color="#1E3A8A",
                       bg="#EFF6FF", border="#BFDBFE"),
    ]
    for i, (k, m, label, warna) in enumerate(kartu1):
        p1_visuals.append(make_kpi_card(f"p1_kpi_{k}", 16 + i * 180, 124, 170, 80, 5 + i, m, label, warna, font_size=16))
    p1_visuals += [
        make_text_card("p1_st_omzet", 16, 205, 350, 22, 13, "Status Omzet", font_size=8.5, color="#475569", transparent=True),
        make_text_card("p1_st_margin", 376, 205, 350, 22, 14, "Status Margin", font_size=8.5, color="#475569", transparent=True),
        make_visual(
            "p1_line_omzet", 16, 236, 756, 232, 15,
            "lineChart",
            {
                "Category": {"projections": [dict(col_proj("dim_tanggal", "tahun_bulan", "Bulan"), active=True),
                                             col_proj("dim_tanggal", "tanggal", "Tanggal")]},
                "Series": {"projections": [col_proj("fact_penjualan_nota", "sumber_data", "Sumber")]},
                "Y": {"projections": [meas_proj("_Measures", "Total Omzet", "Omzet")]},
                "Tooltips": {"projections": [meas_proj("_Measures", "Laba Kotor"), meas_proj("_Measures", "Margin %"),
                                             meas_proj("_Measures", "Jumlah Nota")]},
            },
            title="Tren omzet bulanan, asli dan sintetis (drill down ke tanggal; laba tampil saat disorot)",
            sort=[{"field": col_field("dim_tanggal", "tahun_bulan"), "direction": "Ascending"}],
            objects={"labels": [{"properties": {"show": lit("false")}}]},
        ),
        make_visual(
            "p1_hist_nota", 784, 236, 480, 232, 16,
            "clusteredColumnChart",
            {
                "Category": {"projections": [col_proj("fact_penjualan_nota", "kelompok_nilai_nota", "Nilai Nota (Rp)")]},
                "Y": {"projections": [meas_proj("_Measures", "Nota Bulan Aktif", "Jumlah Nota")]},
            },
            title="Sebaran nilai nota (bulan aktif)",
            sort=[{"field": col_field("fact_penjualan_nota", "kelompok_nilai_nota"), "direction": "Ascending"}],
            objects={"labels": [{"properties": {"show": lit("true")}}]},
        ),
        make_visual(
            "p1_col_hari", 16, 480, 618, 226, 17,
            "clusteredColumnChart",
            {
                "Category": {"projections": [col_proj("dim_tanggal", "nama_hari", "Hari")]},
                "Y": {"projections": [meas_proj("_Measures", "Nota per Hari Bulan Aktif", "Rata-rata Nota per Hari")]},
            },
            title="Rata-rata nota per hari menurut hari (bulan aktif)",
            sort=[{"field": col_field("dim_tanggal", "nama_hari"), "direction": "Ascending"}],
            objects={"labels": [{"properties": {"show": lit("true")}}],
                     "categoryAxis": [{"properties": {"showAxisTitle": lit("false")}}]},
        ),
        make_visual(
            "p1_col_minggu", 646, 480, 618, 226, 18,
            "clusteredColumnChart",
            {
                "Category": {"projections": [col_proj("dim_tanggal", "minggu_ke", "Minggu Ke-")]},
                "Y": {"projections": [meas_proj("_Measures", "Nota per Hari Bulan Aktif", "Rata-rata Nota per Hari")]},
            },
            title="Rata-rata nota per hari menurut minggu ke- dalam bulan (bulan aktif)",
            sort=[{"field": col_field("dim_tanggal", "minggu_ke"), "direction": "Ascending"}],
            objects={"labels": [{"properties": {"show": lit("true")}}]},
        ),
    ]

    # =================== HALAMAN 2: PRODUK DAN KATEGORI ===================
    p2_visuals = header("p2", "Vinji Mart | Produk dan Kategori",
                        "Omzet kumulatif adalah perkiraan: harga jual terbaru dikali stok terjual sejak barang terdaftar") + [
        make_slicer("p2_slc_kat", 16, 62, 310, 74, 1, "dim_barang", "kategori", "Filter Kategori"),
        make_kpi_card("p2_kpi_omzetkum", 338, 62, 224, 74, 2, "Omzet Kumulatif", "Omzet Kumulatif (Perkiraan)", "#0F2942", font_size=15),
        make_kpi_card("p2_kpi_pareto", 572, 62, 224, 74, 3, "Jumlah Barang Pareto 80%", "Barang Penyumbang 80% Omzet", "#1E6091", font_size=17),
        make_kpi_card("p2_kpi_paretopct", 806, 62, 224, 74, 4, "Porsi Barang Pareto 80%", "Porsi dari Seluruh Barang", "#0F766E", font_size=17),
        make_kpi_card("p2_kpi_kritis", 1040, 62, 224, 74, 5, "Jumlah Stok Kritis", "Barang Laris Stok Kritis", "#C2410C", "#FED7AA", font_size=17),
        make_text_card("p2_st_kritis", 1040, 138, 224, 24, 6, "Status Stok Kritis", font_size=8.5, color="#475569", transparent=True),
        make_visual(
            "p2_bar_top10", 16, 164, 618, 306, 7,
            "clusteredBarChart",
            {
                "Category": {"projections": [col_proj("dim_barang", "nama_barang", "Nama Barang")]},
                "Y": {"projections": [meas_proj("_Measures", "Omzet Top 10 Barang", "Omzet Kumulatif")]},
            },
            title="10 barang dengan omzet kumulatif terbesar (perkiraan)",
            sort=[{"field": meas_field("_Measures", "Omzet Top 10 Barang"), "direction": "Descending"}],
            objects={
                "labels": [{"properties": {"show": lit("true"), "fontSize": lit("8D")}}],
                "categoryAxis": [{"properties": {"fontSize": lit("8D"), "showAxisTitle": lit("false")}}],
                "valueAxis": [{"properties": {"showAxisTitle": lit("false")}}],
            },
        ),
        make_visual(
            "p2_bar_kat", 646, 164, 618, 306, 8,
            "clusteredBarChart",
            {
                "Category": {"projections": [col_proj("dim_barang", "kategori", "Kategori")]},
                "Y": {"projections": [meas_proj("_Measures", "Omzet Kumulatif")]},
            },
            title="Omzet kumulatif per kategori (perkiraan)",
            sort=[{"field": meas_field("_Measures", "Omzet Kumulatif"), "direction": "Descending"}],
            objects={
                "labels": [{"properties": {"show": lit("true"), "fontSize": lit("8D")}}],
                "categoryAxis": [{"properties": {"fontSize": lit("8D"), "showAxisTitle": lit("false")}}],
                "valueAxis": [{"properties": {"showAxisTitle": lit("false")}}],
            },
        ),
        make_visual(
            "p2_pareto", 16, 482, 618, 224, 9,
            "lineClusteredColumnComboChart",
            {
                "Category": {"projections": [col_proj("dim_barang", "peringkat_omzet", "Peringkat Barang")]},
                "Y": {"projections": [meas_proj("_Measures", "Omzet Kumulatif")]},
                "Y2": {"projections": [meas_proj("_Measures", "% Kumulatif Peringkat", "% Kumulatif")]},
            },
            title="Pareto omzet kumulatif per peringkat barang (garis: % kumulatif)",
            sort=[{"field": col_field("dim_barang", "peringkat_omzet"), "direction": "Ascending"}],
            objects={"categoryAxis": [{"properties": {"axisType": lit("'Scalar'")}}]},
        ),
        make_visual(
            "p2_tbl_kritis", 646, 482, 618, 224, 10,
            "tableEx",
            {
                "Values": {
                    "projections": [
                        col_proj("dim_barang", "nama_barang", "Nama Barang"),
                        col_proj("dim_barang", "kategori", "Kategori"),
                        col_proj("fact_persediaan_snapshot", "stok_terjual", "Terjual"),
                        col_proj("fact_persediaan_snapshot", "stok_sisa", "Sisa"),
                        meas_proj("_Measures", "Omzet Kumulatif", "Omzet Kumulatif"),
                    ]
                }
            },
            title="Barang laris berstok kritis: cek rak lalu pesan ulang (urut omzet)",
            objects={"columnWidth": [{"properties": {"value": lit("190D")}, "selector": {"metadata": "dim_barang.nama_barang"}}, {"properties": {"value": lit("125D")}, "selector": {"metadata": "dim_barang.kategori"}}, {"properties": {"value": lit("62D")}, "selector": {"metadata": "fact_persediaan_snapshot.stok_terjual"}}, {"properties": {"value": lit("52D")}, "selector": {"metadata": "fact_persediaan_snapshot.stok_sisa"}}, {"properties": {"value": lit("122D")}, "selector": {"metadata": "_Measures.Omzet Kumulatif"}}]},
            sort=[{"field": meas_field("_Measures", "Omzet Kumulatif"), "direction": "Descending"}],
            filter_config=bool_true_filter("p2_kritis", "fact_persediaan_snapshot", "flag_stok_kritis"),
        ),
    ]

    # =================== HALAMAN 3: PERSEDIAAN ===================
    p3_visuals = header("p3", "Vinji Mart | Persediaan dan Risiko Stok",
                        "Nilai persediaan, Days of Inventory, dead stock, dan porsi modal per kategori") + [
        make_slicer("p3_slc_kat", 16, 60, 320, 56, 1, "dim_barang", "kategori", "Filter Kategori"),
        make_slicer("p3_slc_snap", 348, 60, 250, 56, 2, "fact_persediaan_snapshot", "tanggal_snapshot", "Tanggal Snapshot"),
        make_textbox(
            "p3_note", 610, 60, 654, 56, 3,
            "Stok menurut sistem belum sama dengan stok fisik",
            "Barang masuk belum dicatat, jadi angka ini indikasi awal sampai stok opname. DOI untuk seluruh toko.",
            bg="#FFFBEB", title_color="#92400E", sub_color="#475569", title_size="9.5pt", sub_size="8pt", border=True,
        ),
        make_kpi_card("p3_kpi_nilai", 16, 124, 303, 80, 4, "Nilai Persediaan", "Nilai Persediaan (Modal)", "#0F2942", font_size=18),
        make_kpi_card("p3_kpi_doi", 331, 124, 303, 80, 5, "Days of Inventory", "Days of Inventory (Seluruh Toko)", "#1E6091", font_size=18),
        make_kpi_card("p3_kpi_dead_cnt", 646, 124, 303, 80, 6, "Jumlah Dead Stock", "Jumlah Barang Dead Stock", "#B91C1C", "#FECACA", font_size=19),
        make_kpi_card("p3_kpi_dead_mod", 961, 124, 303, 80, 7, "Modal Dead Stock", "Modal Tertahan Dead Stock", "#B91C1C", "#FECACA", font_size=18),
        make_text_card("p3_st_doi", 331, 205, 303, 22, 8, "Status DOI", font_size=8.5, color="#475569", transparent=True),
        make_text_card("p3_st_dead", 646, 205, 303, 22, 9, "Status Dead Stock", font_size=8.5, color="#475569", transparent=True),
        make_visual(
            "p3_bar_modal", 16, 236, 618, 470, 10,
            "clusteredBarChart",
            {
                "Category": {"projections": [col_proj("dim_barang", "kategori", "Kategori")]},
                "Y": {"projections": [meas_proj("_Measures", "% Modal Kategori", "Porsi Modal"),
                                      meas_proj("_Measures", "% Omzet Kategori", "Porsi Omzet")]},
            },
            title="Porsi modal dibanding porsi omzet per kategori (urut porsi modal)",
            sort=[{"field": meas_field("_Measures", "% Modal Kategori"), "direction": "Descending"}],
            objects={
                "labels": [{"properties": {"show": lit("true"), "fontSize": lit("7.5D")}}],
                "categoryAxis": [{"properties": {"fontSize": lit("8D"), "showAxisTitle": lit("false")}}],
                "valueAxis": [{"properties": {"showAxisTitle": lit("false")}}],
            },
        ),
        make_visual(
            "p3_tbl_dead", 646, 236, 618, 470, 11,
            "tableEx",
            {
                "Values": {
                    "projections": [
                        col_proj("dim_barang", "nama_barang", "Nama Barang"),
                        col_proj("dim_barang", "kategori", "Kategori"),
                        col_proj("fact_persediaan_snapshot", "stok_sisa", "Stok Sisa"),
                        col_proj("fact_persediaan_snapshot", "umur_hari", "Umur (Hari)"),
                        meas_proj("_Measures", "Nilai Persediaan", "Modal Tertahan"),
                    ]
                }
            },
            title="Dead stock (terjual 0, umur 90 hari atau lebih): bahan obral atau retur",
            objects={"columnWidth": [{"properties": {"value": lit("190D")}, "selector": {"metadata": "dim_barang.nama_barang"}}, {"properties": {"value": lit("130D")}, "selector": {"metadata": "dim_barang.kategori"}}, {"properties": {"value": lit("62D")}, "selector": {"metadata": "fact_persediaan_snapshot.stok_sisa"}}, {"properties": {"value": lit("78D")}, "selector": {"metadata": "fact_persediaan_snapshot.umur_hari"}}, {"properties": {"value": lit("112D")}, "selector": {"metadata": "_Measures.Nilai Persediaan"}}]},
            sort=[{"field": meas_field("_Measures", "Nilai Persediaan"), "direction": "Descending"}],
            filter_config=bool_true_filter("p3_dead", "fact_persediaan_snapshot", "flag_dead_stock"),
        ),
    ]

    # =================== HALAMAN 4: KONTROL HARGA DAN KUALITAS DATA ===================
    p4_visuals = header("p4", "Vinji Mart | Kontrol Harga dan Kualitas Data",
                        "Barang bermargin 0% atau negatif, kelengkapan kategori, dan stok gudang negatif") + [
        make_slicer("p4_slc_kat", 16, 60, 320, 56, 1, "dim_barang", "kategori", "Filter Kategori"),
        make_slicer("p4_slc_src", 348, 60, 260, 56, 2, "dim_barang", "kategori_sumber", "Sumber Kategori"),
        make_textbox(
            "p4_note", 620, 60, 644, 56, 3,
            "Kualitas data barang",
            "Kategori bawaan DiaTa Kasir hanya terisi 18,0%. ETL menetapkan ulang kategori; target Milestone 2: 100%.",
            bg="#ECFDF5", title_color="#065F46", sub_color="#334155", title_size="9.5pt", sub_size="8pt", border=True,
        ),
        make_visual(
            "p4_gauge_kat", 16, 128, 412, 198, 4,
            "gauge",
            {
                "Y": {"projections": [meas_proj("_Measures", "Kelengkapan Kategori %")]},
                "MinValue": {"projections": [meas_proj("_Measures", "Batas Min Gauge")]},
                "MaxValue": {"projections": [meas_proj("_Measures", "Batas Maks Gauge")]},
            },
            title="Kelengkapan kategori barang (target 100%)",
        ),
        make_kpi_card("p4_kpi_harga", 440, 128, 406, 170, 5, "Barang Margin <= 0", "Barang dengan Harga Jual ≤ Harga Beli", "#B91C1C", "#FECACA", font_size=34),
        make_kpi_card("p4_kpi_gudang", 858, 128, 406, 170, 6, "Stok Gudang Negatif", "Barang dengan Stok Gudang Negatif", "#C2410C", "#FED7AA", font_size=34),
        make_text_card("p4_st_harga", 440, 300, 406, 24, 7, "Status Harga", font_size=8.5, color="#475569", transparent=True),
        make_text_card("p4_st_gudang", 858, 300, 406, 24, 8, "Status Gudang", font_size=8.5, color="#475569", transparent=True),
        make_visual(
            "p4_tbl_harga", 16, 338, 1248, 368, 9,
            "tableEx",
            {
                "Values": {
                    "projections": [
                        col_proj("dim_barang", "kode_barang", "Kode"),
                        col_proj("dim_barang", "nama_barang", "Nama Barang"),
                        col_proj("dim_barang", "kategori", "Kategori"),
                        col_proj("fact_persediaan_snapshot", "harga_beli", "Harga Beli"),
                        col_proj("fact_persediaan_snapshot", "harga_jual", "Harga Jual"),
                        col_proj("fact_persediaan_snapshot", "margin_persen", "Margin (%)"),
                        col_proj("fact_persediaan_snapshot", "stok_terjual", "Stok Terjual"),
                    ]
                }
            },
            title="Barang dengan harga jual sama dengan atau di bawah harga beli (urut stok terjual)",
            objects={"columnWidth": [{"properties": {"value": lit("150D")}, "selector": {"metadata": "dim_barang.kode_barang"}}, {"properties": {"value": lit("330D")}, "selector": {"metadata": "dim_barang.nama_barang"}}, {"properties": {"value": lit("210D")}, "selector": {"metadata": "dim_barang.kategori"}}, {"properties": {"value": lit("120D")}, "selector": {"metadata": "fact_persediaan_snapshot.harga_beli"}}, {"properties": {"value": lit("120D")}, "selector": {"metadata": "fact_persediaan_snapshot.harga_jual"}}, {"properties": {"value": lit("110D")}, "selector": {"metadata": "fact_persediaan_snapshot.margin_persen"}}, {"properties": {"value": lit("120D")}, "selector": {"metadata": "fact_persediaan_snapshot.stok_terjual"}}]},
            sort=[{"field": col_field("fact_persediaan_snapshot", "stok_terjual"), "direction": "Descending"}],
            filter_config={"filters": bool_true_filter("p4_harga", "fact_persediaan_snapshot", "flag_harga_salah")["filters"]
                           + bool_true_filter("p4_snap", "fact_persediaan_snapshot", "is_snapshot_terakhir")["filters"]},
        ),
    ]

    pid1 = write_page("ringkasan_penjualan", "Ringkasan Penjualan", p1_visuals)
    pid2 = write_page("produk_kategori", "Produk dan Kategori", p2_visuals)
    pid3 = write_page("persediaan", "Persediaan", p3_visuals)
    pid4 = write_page("kontrol_harga_kualitas", "Kontrol Harga dan Kualitas", p4_visuals)

    write_json(
        REPORT_DIR / "definition" / "pages" / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [pid1, pid2, pid3, pid4],
            # halaman pembuka; VINJI_HALAMAN=1..4 dipakai saat mengambil screenshot tiap halaman
            "activePageName": [pid1, pid2, pid3, pid4][int(os.environ.get("VINJI_HALAMAN", "1")) - 1],
        },
    )


def build_pbip():
    if OUT.exists():
        # Remove only generated PBIP artifacts (keep any user-saved .pbix!)
        # folder .pbi (cache data hasil Refresh, pengaturan lokal) dipertahankan agar data tidak perlu dimuat ulang
        for p in [OUT / f"{NAME}.pbip", MODEL_DIR, REPORT_DIR]:
            if p.is_dir():
                for anak in p.iterdir():
                    if anak.name == ".pbi":
                        continue
                    shutil.rmtree(anak) if anak.is_dir() else anak.unlink()
            elif p.exists():
                p.unlink()
    OUT.mkdir(parents=True, exist_ok=True)

    write_json(
        OUT / f"{NAME}.pbip",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
            "version": "1.0",
            "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
            "settings": {"enableAutoRecovery": True},
        },
    )

    build_semantic_model()
    build_report()
    print(f"PBIP project generated cleanly at: {OUT / (NAME + '.pbip')}")


if __name__ == "__main__":
    build_pbip()
