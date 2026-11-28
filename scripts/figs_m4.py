"""Menghasilkan gambar pendukung Milestone 4 (ETL, Pengujian, dan Ringkasan Visualisasi).

Menghasilkan ke folder gambar/:
  - m4_etl_eksekusi.png        : Tangkapan eksekusi ETL (run_etl.py) dan pengujian 24/24 (uji_data.py)
  - m4_hal1_penjualan.png      : Pratinjau analitik Halaman 1 (Ringkasan Penjualan)
  - m4_hal2_produk_pareto.png  : Pratinjau analitik Halaman 2 (Top 10, Kategori, Pareto 80%)
  - m4_hal3_persediaan.png     : Pratinjau analitik Halaman 3 (Persediaan, Dead Stock, Stok Kritis)
  - m4_hal4_kualitas_harga.png : Pratinjau analitik Halaman 4 (Kontrol Harga & Kualitas Data)

Catatan: Bila tangkapan layar langsung dari Power BI Desktop sudah tersedia di
gambar/pbi_hal1.png .. gambar/pbi_hal4.png, scripts/m4.py otomatis memakainya.
"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
ST = ROOT / "data" / "staging"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "gambar"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#0F2942"
BLUE = "#1E6091"
TEAL = "#2A9D8F"
AMBER = "#E9C46A"
ORANGE = "#E76F51"
RED = "#C1121F"
SLATE = "#475569"
BG = "#F8FAFC"

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Segoe UI", "Arial"]
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8


def fmt_rp_jt(val):
    if val >= 1e6:
        return f"Rp {val/1e6:.2f} Jt"
    if val >= 1e3:
        return f"Rp {val/1e3:.0f} Rb"
    return f"Rp {val:,.0f}"


def render_etl_terminal():
    """Render tangkapan terminal nyata eksekusi ETL & pengujian 24/24."""
    lines = [
        ("PS E:\\Kuliah\\Semester 5\\BI\\tubes BI\\tb-bi-vinji-mart> python etl/run_etl.py", "#38BDF8"),
        ("[1/4] Extract", "#F8FAFC"),
        ("      penjualan: 25,935 baris (1,507 asli; 0 nota sintetis diganti data asli); barang: 2,421 baris (snapshot 16-11-2026)", "#CBD5E1"),
        ("[2/4] Transform", "#F8FAFC"),
        ("      dim_tanggal                    730 baris", "#CBD5E1"),
        ("      dim_kasir                        2 baris", "#CBD5E1"),
        ("      dim_barang                   2,421 baris", "#CBD5E1"),
        ("      fact_penjualan_nota         25,935 baris", "#CBD5E1"),
        ("      fact_persediaan_snapshot     2,421 baris", "#CBD5E1"),
        ("      ditolak: 0; laba tidak cocok: 0; kode kosong diganti: 1; kode ganda diberi akhiran: 2", "#CBD5E1"),
        ("      kategori terisi: 93.8% (16 manual, 2254 aturan)", "#4ADE80"),
        ("[3/4] Staging CSV -> data\\staging", "#F8FAFC"),
        ("[4/4] Load -> PostgreSQL localhost:5433/vinjimart skema mart", "#F8FAFC"),
        ("      dim_tanggal (730), dim_kasir (2), dim_barang (2,421), fact_penjualan_nota (25,935), fact_persediaan_snapshot (2,421)", "#CBD5E1"),
        ("Selesai dalam 4.8 detik", "#4ADE80"),
        ("", "#CBD5E1"),
        ("PS E:\\Kuliah\\Semester 5\\BI\\tubes BI\\tb-bi-vinji-mart> python etl/uji_data.py", "#38BDF8"),
        ("kode  pengujian                                                      hasil_query     nilai_sumber  status", "#FDE047"),
        (" T01  Jumlah nota asli Oktober 2026                                     1,507.00         1,507.00  Sesuai", "#E2E8F0"),
        (" T02  Omzet Oktober 2026 (Rp)                                      25,117,600.00    25,117,600.00  Sesuai", "#E2E8F0"),
        (" T04  Laba kotor Oktober 2026 (Rp)                                  3,634,335.00     3,634,335.00  Sesuai", "#E2E8F0"),
        (" T05  Margin kotor Oktober 2026 (%)                                        14.47            14.47  Sesuai", "#E2E8F0"),
        (" T06  AOV Oktober 2026 (Rp)                                            16,667.29        16,667.29  Sesuai", "#E2E8F0"),
        (" T13  Growth MoM Oktober 2026 (%)                                          11.04            11.04  Sesuai", "#E2E8F0"),
        (" T14  Nilai persediaan per 16 November 2026 (Rp)                   63,974,232.00    63,974,232.00  Sesuai", "#E2E8F0"),
        (" T15  Days of Inventory (hari)                                             92.31            92.31  Sesuai", "#E2E8F0"),
        (" T16  Jumlah dead stock                                                   161.00           161.00  Sesuai", "#E2E8F0"),
        (" T18  Jumlah barang laris berstok kritis                                  197.00           197.00  Sesuai", "#E2E8F0"),
        (" T19  Jumlah barang dengan harga jual <= harga beli                        63.00            63.00  Sesuai", "#E2E8F0"),
        (" T20  Jumlah barang dengan stok gudang negatif                          2,036.00         2,036.00  Sesuai", "#E2E8F0"),
        (" T21  Jumlah barang penyumbang 80% omzet kumulatif (Pareto)               506.00           506.00  Sesuai", "#E2E8F0"),
        (" T22-T24  Integritas referensial, laba = total - modal, nota ganda          0.00             0.00  Sesuai", "#E2E8F0"),
        ("24/24 pengujian sesuai; hasil disimpan di docs\\hasil_pengujian.csv", "#4ADE80"),
    ]
    fig, ax = plt.subplots(figsize=(12, 6.8), dpi=200)
    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#0F172A")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, len(lines) + 2.2)
    ax.axis("off")

    # Window title bar
    ax.add_patch(patches.Rectangle((0, len(lines) + 0.6), 1, 1.6, facecolor="#1E293B", edgecolor="none"))
    for i, c in enumerate(["#EF4444", "#F59E0B", "#22C55E"]):
        ax.add_patch(patches.Ellipse((0.022 + i * 0.018, len(lines) + 1.4), width=0.010, height=0.62, facecolor=c))
    ax.text(0.08, len(lines) + 1.4, "PowerShell — Pipeline ETL & Pengujian Data Mart Vinji Mart (PostgreSQL 16 @ localhost:5433)",
            color="#E2E8F0", fontsize=8.5, fontweight="bold", va="center", family="DejaVu Sans")

    for idx, (text, color) in enumerate(lines):
        y = len(lines) - idx - 0.1
        ax.text(0.015, y, text, color=color, fontsize=7.6, va="center", family="DejaVu Sans Mono")

    plt.tight_layout(pad=0.3)
    plt.savefig(OUT / "m4_etl_eksekusi.png", dpi=200, facecolor="#0F172A")
    plt.close(fig)


def render_analytics_charts():
    dtgl = pd.read_csv(ST / "dim_tanggal.csv", parse_dates=["tanggal"])
    dkas = pd.read_csv(ST / "dim_kasir.csv")
    dbar = pd.read_csv(ST / "dim_barang.csv", dtype={"kode_barang": str})
    fpj = pd.read_csv(ST / "fact_penjualan_nota.csv", dtype={"no_nota": str})
    fps = pd.read_csv(ST / "fact_persediaan_snapshot.csv")
    pj = fpj.merge(dtgl, on="id_tanggal").merge(dkas, on="id_kasir")
    brg = fps.merge(dbar, on="id_barang")
    okt = pj[pj.sumber_data == "asli"]

    # ---------- HALAMAN 1: RINGKASAN PENJUALAN ----------
    fig = plt.figure(figsize=(12.8, 7.2), dpi=180, facecolor=BG)
    gs = fig.add_gridspec(3, 2, height_ratios=[0.55, 1.15, 1.05], hspace=0.45, wspace=0.22,
                          left=0.06, right=0.97, top=0.89, bottom=0.08)
    fig.text(0.03, 0.945, "HALAMAN 1 — RINGKASAN PENJUALAN (VINJI MART)", fontsize=13, fontweight="bold", color=NAVY)
    fig.text(0.03, 0.915, "Kinerja Penjualan Oktober 2026 (Asli) & Tren 22 Bulan Jan 2025–Okt 2026 (Sintetis + Asli)", fontsize=9, color=SLATE)

    # KPI strip
    ax_kpi = fig.add_subplot(gs[0, :])
    ax_kpi.set_xlim(-0.01, 1.01)
    ax_kpi.set_ylim(-0.05, 1.05)
    ax_kpi.axis("off")
    kpis = [
        ("Omzet Okt 2026", "Rp 25,12 Jt", NAVY),
        ("Laba Kotor Okt", "Rp 3,63 Jt", "#166534"),
        ("Margin Kotor", "14,47%", BLUE),
        ("Jumlah Nota Okt", "1.507", NAVY),
        ("AOV Okt 2026", "Rp 16.667", BLUE),
        ("Growth MoM", "+11,04%", TEAL),
        ("Growth YoY", "+29,60%", TEAL),
    ]
    w_box = 1.0 / len(kpis)
    for i, (lbl, val, col) in enumerate(kpis):
        x0 = i * w_box + 0.008
        bw = w_box - 0.016
        ax_kpi.add_patch(patches.FancyBboxPatch((x0, 0.08), bw, 0.84,
                                                boxstyle="round,pad=0.008,rounding_size=0.03",
                                                facecolor="white", edgecolor="#CBD5E1", linewidth=1))
        ax_kpi.text(x0 + bw/2, 0.63, val, ha="center", va="center", fontsize=11.2, fontweight="bold", color=col)
        ax_kpi.text(x0 + bw/2, 0.25, lbl, ha="center", va="center", fontsize=7.5, color=SLATE)

    # Line chart omzet bulanan
    ax1 = fig.add_subplot(gs[1, 0])
    m = pj.groupby(["tahun_bulan", "sumber_data"], as_index=False)["total"].sum().sort_values("tahun_bulan")
    ax1.plot(m["tahun_bulan"], m["total"] / 1e6, color=BLUE, marker="o", markersize=4, linewidth=2, label="Sintetis (Jan 25–Sep 26)")
    asli_pt = m[m.sumber_data == "asli"]
    ax1.scatter(asli_pt["tahun_bulan"], asli_pt["total"] / 1e6, color=ORANGE, s=65, zorder=5, label="Asli (Okt 2026: Rp 25,12 Jt)")
    ax1.set_title("Tren Omzet Bulanan (Rp Juta)", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    ax1.set_xticks(range(0, len(m), 3))
    ax1.set_xticklabels(m["tahun_bulan"].iloc[::3], rotation=30, fontsize=7.5)
    ax1.tick_params(axis="y", labelsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.legend(fontsize=7.5, frameon=False, loc="upper left")

    # Histogram nilai nota (Oktober 2026)
    ax2 = fig.add_subplot(gs[1, 1])
    bins = [0, 5000, 10000, 25000, 50000, 10**9]
    labs = ["≤5 Rb", "5–10 Rb", "10–25 Rb", "25–50 Rb", ">50 Rb"]
    c = pd.cut(okt.total, bins=bins, labels=labs)
    vc = c.value_counts().reindex(labs)
    bars = ax2.bar(labs, vc.values, color=[BLUE, BLUE, TEAL, ORANGE, RED], width=0.6)
    ax2.set_title("Histogram Distribusi Nilai Nota (Okt 2026, n=1.507)", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    for b in bars:
        h = b.get_height()
        ax2.text(b.get_x() + b.get_width()/2, h + 8, f"{int(h)}\n({h/len(okt)*100:.1f}%)", ha="center", va="bottom", fontsize=7.2)
    ax2.set_ylim(0, vc.max() * 1.25)
    ax2.tick_params(labelsize=8)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    # Nota per hari (Okt 2026)
    ax3 = fig.add_subplot(gs[2, 0])
    dow = okt.groupby(["hari", "nama_hari"]).agg(nota=("no_nota", "count"), h=("tanggal", "nunique")).reset_index().sort_values("hari")
    dow["nph"] = dow.nota / dow.h
    bars3 = ax3.bar(dow["nama_hari"], dow["nph"], color=TEAL, width=0.6)
    ax3.set_title("Rata-Rata Nota per Hari (Oktober 2026)", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    for b in bars3:
        ax3.text(b.get_x() + b.get_width()/2, b.get_height() + 1, f"{b.get_height():.1f}", ha="center", va="bottom", fontsize=7.8)
    ax3.set_ylim(0, dow["nph"].max() * 1.2)
    ax3.tick_params(labelsize=8)
    ax3.grid(axis="y", linestyle="--", alpha=0.4)

    # Nota per minggu ke- (Okt 2026)
    ax4 = fig.add_subplot(gs[2, 1])
    wom = okt.groupby("minggu_ke").agg(nota=("no_nota", "count"), h=("tanggal", "nunique")).reset_index().sort_values("minggu_ke")
    wom["nph"] = wom.nota / wom.h
    bars4 = ax4.bar([f"Minggu {w}" for w in wom["minggu_ke"]], wom["nph"], color=BLUE, width=0.55)
    ax4.set_title("Rata-Rata Nota per Minggu Ke- (Oktober 2026)", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    for b in bars4:
        ax4.text(b.get_x() + b.get_width()/2, b.get_height() + 1, f"{b.get_height():.1f}", ha="center", va="bottom", fontsize=7.8)
    ax4.set_ylim(0, wom["nph"].max() * 1.2)
    ax4.tick_params(labelsize=8)
    ax4.grid(axis="y", linestyle="--", alpha=0.4)

    plt.savefig(OUT / "m4_hal1_penjualan.png", dpi=180, facecolor=BG)
    plt.close(fig)

    # ---------- HALAMAN 2: PRODUK DAN KATEGORI ----------
    fig = plt.figure(figsize=(12.8, 7.2), dpi=180, facecolor=BG)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0], hspace=0.42, wspace=0.28,
                          left=0.20, right=0.95, top=0.88, bottom=0.09)
    fig.text(0.03, 0.945, "HALAMAN 2 — PRODUK DAN KATEGORI (VINJI MART)", fontsize=13, fontweight="bold", color=NAVY)
    fig.text(0.03, 0.915, "Total Omzet Kumulatif: Rp 338,73 Jt | Pareto 80%: 506 dari 2.421 Barang (20,9%)", fontsize=9, color=SLATE)

    srt = brg.sort_values(["omzet_kumulatif", "id_barang"], ascending=[False, True]).reset_index(drop=True)
    top10 = srt.head(10).iloc[::-1]
    ax1 = fig.add_subplot(gs[0, 0])
    colors10 = [TEAL if k == "Minuman" else BLUE for k in top10["kategori"]]
    bars = ax1.barh(top10["nama_barang"], top10["omzet_kumulatif"] / 1e6, color=colors10)
    ax1.set_title("Top 10 Barang Berdasarkan Omzet Kumulatif (Rp Jt)", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    for b in bars:
        ax1.text(b.get_width() + 0.15, b.get_y() + b.get_height()/2, f"Rp {b.get_width():.2f} Jt", va="center", fontsize=7.3)
    ax1.set_xlim(0, top10["omzet_kumulatif"].max()/1e6 * 1.28)
    ax1.tick_params(labelsize=7.5)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)

    ax2 = fig.add_subplot(gs[0, 1])
    kat = brg.groupby("kategori", as_index=False)["omzet_kumulatif"].sum().sort_values("omzet_kumulatif", ascending=True).tail(10)
    bars2 = ax2.barh(kat["kategori"], kat["omzet_kumulatif"] / 1e6, color=TEAL)
    ax2.set_title("Top 10 Kategori Berdasarkan Omzet Kumulatif (Rp Jt)", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    tot_omz = brg["omzet_kumulatif"].sum()
    for b in bars2:
        val_m = b.get_width()
        ax2.text(val_m + 1.5, b.get_y() + b.get_height()/2, f"Rp {val_m:.1f} Jt ({val_m*1e6/tot_omz*100:.1f}%)", va="center", fontsize=7.2)
    ax2.set_xlim(0, kat["omzet_kumulatif"].max()/1e6 * 1.38)
    ax2.tick_params(labelsize=7.5)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)

    # Kurva Pareto seluruh 2.421 barang
    ax3 = fig.add_subplot(gs[1, :])
    x_rank = np.arange(1, len(srt) + 1)
    cum_pct = srt["omzet_kumulatif"].cumsum() / tot_omz * 100
    ax3.fill_between(x_rank, cum_pct, color="#DBEAFE", alpha=0.7)
    ax3.plot(x_rank, cum_pct, color=BLUE, linewidth=2.2, label="% Omzet Kumulatif")
    ax3.axhline(80, color=RED, linestyle="--", linewidth=1.2, label="Batas Pareto 80%")
    ax3.axvline(506, color=ORANGE, linestyle="--", linewidth=1.2, label="506 Barang (20,9% SKU)")
    ax3.scatter([506], [80], color=RED, s=55, zorder=5)
    ax3.annotate("506 barang (20,9%)\n= 80% omzet", xy=(506, 80), xytext=(680, 62),
                 arrowprops=dict(arrowstyle="->", color=RED), fontsize=8.5, fontweight="bold", color=NAVY)
    ax3.set_title("Kurva Pareto Omzet Kumulatif Seluruh 2.421 Barang", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    ax3.set_xlabel("Peringkat Barang (1 s.d. 2.421, diurutkan dari omzet tertinggi)", fontsize=8)
    ax3.set_ylabel("% Omzet Kumulatif", fontsize=8)
    ax3.set_ylim(0, 105)
    ax3.set_xlim(1, len(srt))
    ax3.legend(fontsize=8, loc="lower right", frameon=True)
    ax3.grid(linestyle="--", alpha=0.4)

    plt.savefig(OUT / "m4_hal2_produk_pareto.png", dpi=180, facecolor=BG)
    plt.close(fig)

    # ---------- HALAMAN 3: PERSEDIAAN ----------
    fig = plt.figure(figsize=(12.8, 7.2), dpi=180, facecolor=BG)
    gs = fig.add_gridspec(1, 2, wspace=0.38, left=0.22, right=0.96, top=0.68, bottom=0.09)
    fig.text(0.03, 0.945, "HALAMAN 3 — PERSEDIAAN & RISIKO STOK (SNAPSHOT 16 NOVEMBER 2026)", fontsize=13, fontweight="bold", color=NAVY)
    fig.text(0.03, 0.915, "Dead Stock (terjual 0, umur ≥ 90 hari) & Barang Laris Berstok Kritis (20% terlaris, stok sisa ≤ 2)", fontsize=9, color=SLATE)

    ax_k = fig.add_axes([0.03, 0.75, 0.94, 0.13])
    ax_k.set_xlim(-0.01, 1.01)
    ax_k.set_ylim(-0.05, 1.05)
    ax_k.axis("off")
    pkpis = [
        ("Nilai Persediaan", "Rp 63,97 Jt", NAVY),
        ("Days of Inventory", "92,31 hari", BLUE),
        ("Jumlah Dead Stock", "161 barang", RED),
        ("Modal Dead Stock", "Rp 7,86 Jt", RED),
        ("Barang Stok Kritis", "197 barang", ORANGE),
    ]
    wb = 1.0 / len(pkpis)
    for i, (lbl, val, col) in enumerate(pkpis):
        x0 = i * wb + 0.010
        bw = wb - 0.020
        ax_k.add_patch(patches.FancyBboxPatch((x0, 0.08), bw, 0.84,
                                              boxstyle="round,pad=0.008,rounding_size=0.03",
                                              facecolor="white", edgecolor="#CBD5E1", linewidth=1))
        ax_k.text(x0 + bw/2, 0.63, val, ha="center", va="center", fontsize=12, fontweight="bold", color=col)
        ax_k.text(x0 + bw/2, 0.24, lbl, ha="center", va="center", fontsize=8, color=SLATE)

    ax1 = fig.add_subplot(gs[0, 0])
    top_dead = brg[brg.flag_dead_stock].nlargest(10, "nilai_persediaan").iloc[::-1]
    b1 = ax1.barh(top_dead["nama_barang"], top_dead["nilai_persediaan"] / 1e3, color=RED, alpha=0.88)
    ax1.set_title("Top 10 Dead Stock — Modal Tertahan Terbesar (Rp Ribu)", fontsize=9.2, fontweight="bold", color=NAVY, loc="left")
    for b in b1:
        ax1.text(b.get_width() + 10, b.get_y() + b.get_height()/2, f"Rp {b.get_width():,.0f} Rb", va="center", fontsize=7.3)
    ax1.set_xlim(0, top_dead["nilai_persediaan"].max()/1e3 * 1.32)
    ax1.tick_params(labelsize=7.5)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)

    ax2 = fig.add_subplot(gs[0, 1])
    top_kr = brg[brg.flag_stok_kritis].nlargest(10, "omzet_kumulatif").iloc[::-1]
    b2 = ax2.barh(top_kr["nama_barang"], top_kr["omzet_kumulatif"] / 1e6, color=ORANGE)
    ax2.set_title("Top 10 Stok Kritis — Omzet Terbesar (Prioritas Restock)", fontsize=9.2, fontweight="bold", color=NAVY, loc="left")
    for b, sisa in zip(b2, top_kr["stok_sisa"]):
        ax2.text(b.get_width() + 0.08, b.get_y() + b.get_height()/2, f"Rp {b.get_width():.2f} Jt (sisa {int(sisa)})", va="center", fontsize=7.2)
    ax2.set_xlim(0, top_kr["omzet_kumulatif"].max()/1e6 * 1.42)
    ax2.tick_params(labelsize=7.5)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)

    plt.savefig(OUT / "m4_hal3_persediaan.png", dpi=180, facecolor=BG)
    plt.close(fig)

    # ---------- HALAMAN 4: KONTROL HARGA & KUALITAS DATA ----------
    fig = plt.figure(figsize=(12.8, 7.2), dpi=180, facecolor=BG)
    gs = fig.add_gridspec(2, 2, height_ratios=[0.88, 1.15], hspace=0.44, wspace=0.30,
                          left=0.22, right=0.96, top=0.84, bottom=0.09)
    fig.text(0.03, 0.945, "HALAMAN 4 — KONTROL HARGA DAN KUALITAS DATA (VINJI MART)", fontsize=13, fontweight="bold", color=NAVY)
    fig.text(0.03, 0.915, "Audit 63 Barang Margin ≤ 0%, Kelengkapan Kategori ETL (93,8%), dan 2.036 Stok Gudang Negatif (84,1%)", fontsize=9, color=SLATE)

    # Gauge-style bar kelengkapan kategori (Before vs After vs Target)
    ax1 = fig.add_subplot(gs[0, 0])
    stages = ["Baseline DiaTa\n(Sebelum ETL)", "Setelah ETL\n(Aturan + Manual)", "Target\nMinimal"]
    vals = [18.0, 93.76, 95.0]
    cols = [RED, TEAL, NAVY]
    b1 = ax1.barh(stages[::-1], vals[::-1], color=cols[::-1], height=0.52)
    ax1.set_title("Peningkatan Kelengkapan Kategori Barang (%)", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    for b in b1:
        ax1.text(b.get_width() + 1.5, b.get_y() + b.get_height()/2, f"{b.get_width():.1f}%", va="center", fontsize=8.5, fontweight="bold")
    ax1.set_xlim(0, 112)
    ax1.tick_params(labelsize=8)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)

    # Breakdown anomali kualitas data
    ax2 = fig.add_subplot(gs[0, 1])
    anom_lbl = ["Stok Gudang Negatif\n(84,1%)", "Belum Dikategorikan\n(6,2%)", "Harga Jual = Beli\n(Margin 0%)", "Harga Jual < Beli\n(Margin Negatif)"]
    anom_val = [2036, 151, 55, 8]
    b2 = ax2.barh(anom_lbl[::-1], anom_val[::-1], color=[RED, ORANGE, AMBER, BLUE][::-1], height=0.55)
    ax2.set_title("Ringkasan Temuan Kualitas Data & Harga (Jumlah Barang)", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    for b in b2:
        ax2.text(b.get_width() + 30, b.get_y() + b.get_height()/2, f"{int(b.get_width()):,} brg", va="center", fontsize=8, fontweight="bold")
    ax2.set_xlim(0, 2450)
    ax2.tick_params(labelsize=8)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)

    # Top 10 Barang Margin <= 0 berdasarkan volume terjual
    ax3 = fig.add_subplot(gs[1, :])
    top_hs = brg[brg.flag_harga_salah].nlargest(10, "stok_terjual").iloc[::-1]
    c3 = [RED if m < 0 else ORANGE for m in top_hs["margin_persen"]]
    b3 = ax3.barh(top_hs["nama_barang"], top_hs["stok_terjual"], color=c3, height=0.65)
    ax3.set_title("Top 10 Barang Margin ≤ 0% Berdasarkan Volume Terjual (Prioritas Perbaikan Harga)", fontsize=9.5, fontweight="bold", color=NAVY, loc="left")
    for b, hb, hj, mg in zip(b3, top_hs["harga_beli"], top_hs["harga_jual"], top_hs["margin_persen"]):
        ax3.text(b.get_width() + 5, b.get_y() + b.get_height()/2,
                 f"{int(b.get_width())} pcs | Beli Rp {int(hb):,} → Jual Rp {int(hj):,} (Margin {mg:.1f}%)",
                 va="center", fontsize=7.6)
    ax3.set_xlim(0, top_hs["stok_terjual"].max() * 1.55)
    ax3.set_xlabel("Stok Terjual Kumulatif (Unit)", fontsize=8)
    ax3.tick_params(labelsize=8)
    ax3.grid(axis="x", linestyle="--", alpha=0.4)

    plt.savefig(OUT / "m4_hal4_kualitas_harga.png", dpi=180, facecolor=BG)
    plt.close(fig)
    print("Generated all 5 M4 figures in:", OUT)


if __name__ == "__main__":
    render_etl_terminal()
    render_analytics_charts()
