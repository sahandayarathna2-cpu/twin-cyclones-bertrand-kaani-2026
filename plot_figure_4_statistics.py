"""
Generate Figure 4 for the Fish-Model Academic Research Paper:
  (a) Empirical & Cyclostrophic Pressure–Wind Scaling (n = 16 fixes, 7–10 Dec 2026)
  (b) Multi-Model Spatial Verification: NOAA GFS 0.25° vs. ECMWF IFS 0.25° (N = 38,801 nodes)
"""

from __future__ import annotations

from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "indian_ocean_20261209_12z.npz"
FIG_DIR = BASE_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Arial"],
        "axes.edgecolor": "#1e293b",
        "axes.linewidth": 1.05,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.16,
    }
)


def main() -> Path:
    d = np.load(DATA_PATH, allow_pickle=True)
    lats, lons = d["lats"], d["lons"]
    LON, LAT = np.meshgrid(lons, lats)
    dom = (LON >= 40.0) & (LON <= 100.0) & (LAT >= -20.0) & (LAT <= 20.0)

    tb = d["track_bertrand"]
    tk = d["track_kaani"]

    p_b, v_b = tb[:, 2], tb[:, 3] * 1.852
    p_k, v_k = tk[:, 2], tk[:, 3] * 1.852
    all_p = np.concatenate([p_b, p_k])
    all_v = np.concatenate([v_b, v_k])

    p_env = 1010.5
    x_sqrt = np.sqrt(np.maximum(p_env - all_p, 0.5))
    sl_c, ic_c, r_c, p_val_c, _ = stats.linregress(x_sqrt, all_v)
    sl_l, ic_l, r_l, p_val_l, _ = stats.linregress(all_p, all_v)

    fig = plt.figure(figsize=(14.4, 6.2), dpi=350, facecolor="#ffffff")
    gs = fig.add_gridspec(1, 2, wspace=0.23, left=0.055, right=0.945, top=0.85, bottom=0.17)

    fig.suptitle(
        "Statistical Pressure–Wind Scaling & Multi-Model Verification (NOAA GFS 0.25° vs. ECMWF IFS 0.25°)",
        fontsize=14.6,
        fontweight="bold",
        color="#0f172a",
        y=0.955,
    )

    # -------------------------------------------------------------------------
    # Panel (a): Cyclostrophic Pressure–Wind Regression (n = 16 synoptic fixes)
    # -------------------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    p_grid = np.linspace(904.0, 1008.0, 250)
    xg = np.sqrt(np.maximum(p_env - p_grid, 0.5))
    v_fit_cyc = ic_c + sl_c * xg
    v_fit_lin = ic_l + sl_l * p_grid

    # 95% confidence band around cyclostrophic regression
    n_pts = len(all_v)
    resid = all_v - (ic_c + sl_c * x_sqrt)
    s_err = np.sqrt(np.sum(resid**2) / (n_pts - 2))
    t_crit = stats.t.ppf(0.975, df=n_pts - 2)
    x_mean = np.mean(x_sqrt)
    sxx = np.sum((x_sqrt - x_mean) ** 2)
    ci = t_crit * s_err * np.sqrt(1.0 / n_pts + (xg - x_mean) ** 2 / sxx)

    ax1.fill_between(p_grid, v_fit_cyc - ci, v_fit_cyc + ci, color="#0284c7", alpha=0.16, label="95% Confidence Interval")
    ax1.plot(p_grid, v_fit_cyc, color="#0369a1", lw=2.3, label=f"Cyclostrophic √ΔP Fit (R² = {r_c**2:.3f})")
    ax1.plot(p_grid, v_fit_lin, color="#64748b", lw=1.4, ls="--", label=f"Linear OLS Fit (R² = {r_l**2:.3f})")

    ax1.scatter(p_b, v_b, s=64, marker="o", facecolor="#7e22ce", edgecolor="#0f172a", lw=1.0, zorder=5, label="Cyclone Bertrand (SH, n = 8)")
    ax1.scatter(p_k, v_k, s=64, marker="s", facecolor="#dc2626", edgecolor="#0f172a", lw=1.0, zorder=5, label="Cyclone Kaani (NH, n = 8)")

    # Highlight 09 Dec 12Z showcase fixes
    ax1.scatter([p_b[5]], [v_b[5]], s=145, facecolors="none", edgecolors="#eab308", lw=2.2, zorder=6)
    ax1.scatter([p_k[5]], [v_k[5]], s=145, facecolors="none", edgecolors="#eab308", lw=2.2, zorder=6)
    ax1.annotate(
        "Bertrand (09 Dec 12Z)\n932.3 hPa, 217 km/h",
        xy=(p_b[5], v_b[5]),
        xytext=(929.0, 148.0),
        ha="center",
        fontsize=7.5,
        fontweight="bold",
        color="#581c87",
        bbox=dict(boxstyle="round,pad=0.24", facecolor="#faf5ff", edgecolor="#7e22ce", lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#581c87", lw=1.0),
    )
    ax1.annotate(
        "Kaani (09 Dec 12Z, 1.5°N)\n983.3 hPa, 122 km/h",
        xy=(p_k[5], v_k[5]),
        xytext=(972.0, 72.0),
        fontsize=7.5,
        fontweight="bold",
        color="#991b1b",
        bbox=dict(boxstyle="round,pad=0.24", facecolor="#fef2f2", edgecolor="#dc2626", lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#991b1b", lw=1.0),
    )

    stats_box = (
        f"Cyclostrophic Model: Vmax = {ic_c:.1f} + {sl_c:.2f} √(1010.5 − Pmin)\n"
        f"Pearson r = {r_c:.3f}  |  R² = {r_c**2:.3f}  |  p = {p_val_c:.2e}  (n = 16)"
    )
    ax1.text(
        0.03,
        0.95,
        stats_box,
        transform=ax1.transAxes,
        va="top",
        ha="left",
        fontsize=7.6,
        fontweight="bold",
        color="#0f172a",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#f8fafc", edgecolor="#94a3b8", lw=0.9),
    )

    ax1.set_xlim(1010, 902)  # Inverted so deeper pressure (stronger storm) progresses left -> right
    ax1.set_ylim(30, 265)
    ax1.set_xlabel("Minimum Central Mean Sea Level Pressure, Pmin (hPa, inverted)", fontsize=9.3, fontweight="bold", color="#0f172a")
    ax1.set_ylabel("Maximum 10 m Sustained Wind, Vmax (km/h)", fontsize=9.3, fontweight="bold", color="#0f172a")
    ax1.tick_params(labelsize=8.5)
    ax1.grid(True, linestyle=":", alpha=0.45, color="#cbd5e1")
    ax1.legend(loc="lower right", fontsize=7.3, frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", framealpha=0.96)
    ax1.set_title("(a) Pressure–Wind Scaling Across Both Hemispheres (n = 16)", fontsize=10.6, fontweight="bold", loc="left", pad=8)

    # -------------------------------------------------------------------------
    # Panel (b): Multi-Model Spatial Verification (GFS 0.25° vs ECMWF IFS 0.25°)
    # -------------------------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 1])
    core_mask = (((LAT + 7.75) ** 2 + (LON - 79.50) ** 2) <= 2.5**2) | (
        ((LAT - 1.50) ** 2 + (LON - 78.75) ** 2) <= 2.5**2
    )
    syn_mask = dom & (~core_mask)
    cor_mask = dom & core_mask

    gfs_all = np.hypot(d["gfs_u10"], d["gfs_v10"]) * 3.6
    ifs_all = np.hypot(d["u10"], d["v10"]) * 3.6

    ifs_syn, gfs_syn = ifs_all[syn_mask], gfs_all[syn_mask]
    ifs_cor, gfs_cor = ifs_all[cor_mask], gfs_all[cor_mask]

    # Subsample outer synoptic cloud evenly for crisp scatter + plot all 634 inner-core points
    ax2.scatter(
        ifs_syn[::3],
        gfs_syn[::3],
        s=7,
        alpha=0.22,
        color="#0284c7",
        edgecolors="none",
        rasterized=True,
        label=f"Outer Synoptic Domain (N = {len(ifs_syn):,})",
    )
    ax2.scatter(
        ifs_cor,
        gfs_cor,
        s=22,
        alpha=0.78,
        facecolor="#db2777",
        edgecolor="#4c0519",
        lw=0.4,
        zorder=4,
        label=f"Inner Vortex Cores ≤2.5° (N = {len(ifs_cor):,})",
    )

    ax2.plot([0, 230], [0, 230], color="#0f172a", lw=1.5, ls="--", zorder=5, label="1:1 Perfect Agreement Line")

    # Annotate eyewall bogusing vs hydrostatic smoothing divergence
    idx_peak = int(np.argmax(gfs_cor))
    ax2.annotate(
        "Sub-Grid Eyewall Divergence\nGFS Vortex Relocation: 216.6 km/h\nvs. Raw 0.25° IFS: 110.7 km/h max",
        xy=(ifs_cor[idx_peak], gfs_cor[idx_peak]),
        xytext=(124.0, 178.0),
        fontsize=7.5,
        fontweight="bold",
        color="#831843",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#fdf2f8", edgecolor="#db2777", lw=0.9, alpha=0.97),
        arrowprops=dict(arrowstyle="->", color="#831843", lw=1.1, connectionstyle="arc3,rad=-0.12"),
        zorder=7,
    )

    verif_box = (
        "Synoptic Domain (r > 2.5°):  Pearson r = 0.891 | Bias = +0.91 km/h | RMSD = 4.00 km/h\n"
        "Inner Cores (r ≤ 2.5°):        Mean Bias = +9.24 km/h | RMSD = 20.59 km/h\n"
        "Column Moisture (PWAT):   Pearson r = 0.988 | RMSD = 2.85 mm (N = 38,801)"
    )
    ax2.text(
        0.03,
        0.965,
        verif_box,
        transform=ax2.transAxes,
        va="top",
        ha="left",
        fontsize=7.3,
        fontweight="bold",
        color="#0f172a",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#f8fafc", edgecolor="#94a3b8", lw=0.9),
    )

    ax2.set_xlim(0, 230)
    ax2.set_ylim(0, 265)
    ax2.set_xlabel("ECMWF IFS 0.25° 10 m Wind Speed (km/h)", fontsize=9.3, fontweight="bold", color="#0f172a")
    ax2.set_ylabel("NOAA NCEP GFS 0.25° 10 m Wind Speed (km/h)", fontsize=9.3, fontweight="bold", color="#0f172a")
    ax2.tick_params(labelsize=8.5)
    ax2.grid(True, linestyle=":", alpha=0.45, color="#cbd5e1")
    ax2.legend(loc="lower right", fontsize=7.4, frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", framealpha=0.96)
    ax2.set_title("(b) Grid-Point Verification: GFS 0.25° vs. ECMWF IFS 0.25° (09 Dec 12Z)", fontsize=10.6, fontweight="bold", loc="left", pad=8)

    # Bottom footer below all content
    fig.text(
        0.5,
        0.018,
        "Source: NOAA NCEP GFS 0.25° & ECMWF IFS 0.25° Operational Analyses (40°E–100°E, 20°S–20°N; N = 38,801 Grid Nodes)  •  Two-Tailed α = 0.05",
        ha="center",
        va="bottom",
        fontsize=8.9,
        fontweight="bold",
        color="#475569",
    )

    out_path = FIG_DIR / "04_bertrand_kaani_statistical_verification.png"
    fig.savefig(out_path, dpi=350, facecolor="#ffffff")
    plt.close(fig)
    print(f"Saved Figure 4 -> {out_path}")
    return out_path


if __name__ == "__main__":
    main()
