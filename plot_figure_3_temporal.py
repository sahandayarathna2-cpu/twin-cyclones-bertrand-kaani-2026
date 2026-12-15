"""
Generate Figure 3 for the Mini-Research Report:
4-Day Temporal Evolution of Intensity (Wind & MSLP), Equatorial Proximity,
and Inter-Cyclone Geodesic Separation Distance (7–10 December 2026).
"""

from __future__ import annotations

from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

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


def haversine_km(lat1: np.ndarray, lon1: np.ndarray, lat2: np.ndarray, lon2: np.ndarray) -> np.ndarray:
    r_earth = 6371.0
    p1, l1, p2, l2 = map(np.deg2rad, (lat1, lon1, lat2, lon2))
    dlat = p2 - p1
    dlon = l2 - l1
    a = np.sin(dlat / 2.0) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dlon / 2.0) ** 2
    return 2.0 * r_earth * np.arcsin(np.sqrt(a))


def main() -> Path:
    raw = np.load(DATA_PATH, allow_pickle=True)
    tb = raw["track_bertrand"]  # [lat, lon, msl_hpa, vmax_kt]
    tk = raw["track_kaani"]
    labels = [str(x) for x in raw["track_labels"]]
    x = np.arange(len(labels))
    short_lbls = [lbl.replace(" Dec ", "\n") for lbl in labels]

    sep_km = haversine_km(tb[:, 0], tb[:, 1], tk[:, 0], tk[:, 1])
    b_kmh = tb[:, 3] * 1.852
    k_kmh = tk[:, 3] * 1.852

    fig = plt.figure(figsize=(14.4, 6.2), dpi=350, facecolor="#ffffff")
    gs = fig.add_gridspec(1, 2, wspace=0.24, left=0.055, right=0.945, top=0.85, bottom=0.16)

    fig.suptitle(
        "4-Day Synoptic Evolution & Inter-Hemispheric Coupling of Twin Cyclones Bertrand & Kaani",
        fontsize=15.0,
        fontweight="bold",
        color="#0f172a",
        y=0.955,
    )

    # -------------------------------------------------------------------------
    # Panel (a): Peak 10 m Wind Speed (km/h) & Minimum Central Pressure (hPa)
    # -------------------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.axvspan(4.75, 5.25, color="#fef08a", alpha=0.42, zorder=0)
    ax1.axvline(5.0, color="#ca8a04", lw=1.4, ls="--", zorder=1)
    ax1.text(
        5.0,
        252,
        "Meteosat-9\n09 Dec 12Z",
        ha="center",
        va="top",
        fontsize=7.6,
        fontweight="bold",
        color="#854d0e",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#fef9c3", edgecolor="#eab308", lw=0.9),
    )

    l1 = ax1.plot(x, b_kmh, "-o", color="#7e22ce", lw=2.3, ms=6, label="Bertrand Max Wind (km/h)")
    l2 = ax1.plot(x, k_kmh, "-s", color="#dc2626", lw=2.3, ms=6, label="Kaani Max Wind (km/h)")

    ax1.axhline(63.0, color="#94a3b8", lw=0.8, ls=":")
    ax1.text(0.08, 66.0, "TS (63 km/h / 34 kt)", fontsize=7.2, color="#475569", fontweight="bold")
    ax1.axhline(119.0, color="#94a3b8", lw=0.8, ls=":")
    ax1.text(3.85, 122.0, "Cat 1 (119 km/h / 64 kt)", fontsize=7.2, color="#475569", fontweight="bold", ha="center")
    ax1.axhline(209.0, color="#94a3b8", lw=0.8, ls=":")
    ax1.text(0.08, 212.0, "Cat 4 (209 km/h / 113 kt)", fontsize=7.2, color="#475569", fontweight="bold")

    ax1.set_ylim(30, 262)
    ax1.set_xticks(x)
    ax1.set_xticklabels(short_lbls, fontsize=8.0)
    ax1.set_ylabel("Maximum 10 m Sustained Wind (km/h)", fontsize=9.5, fontweight="bold", color="#581c87")
    ax1.tick_params(axis="y", colors="#581c87", labelsize=8.6)
    ax1.grid(True, linestyle=":", alpha=0.45, color="#cbd5e1")

    ax1_p = ax1.twinx()
    l3 = ax1_p.plot(x, tb[:, 2], "--^", color="#3b0764", lw=1.6, ms=5, alpha=0.82, label="Bertrand Min MSLP (hPa)")
    l4 = ax1_p.plot(x, tk[:, 2], "--v", color="#991b1b", lw=1.6, ms=5, alpha=0.82, label="Kaani Min MSLP (hPa)")
    ax1_p.set_ylim(900, 1018)
    ax1_p.set_ylabel("Minimum Central Pressure (hPa)", fontsize=9.5, fontweight="bold", color="#0f172a")
    ax1_p.tick_params(axis="y", colors="#0f172a", labelsize=8.6)

    lns = l1 + l2 + l3 + l4
    ax1.legend(
        lns,
        [l.get_label() for l in lns],
        loc="lower right",
        fontsize=7.3,
        frameon=True,
        facecolor="#ffffff",
        edgecolor="#cbd5e1",
        framealpha=0.96,
    )
    ax1.set_title("(a) 12-Hourly Wind Intensity & Central Pressure Trajectory", fontsize=10.8, fontweight="bold", loc="left", pad=8)

    # -------------------------------------------------------------------------
    # Panel (b): Latitude Straddling Equator & Inter-Centroid Distance (km)
    # -------------------------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.axhspan(-5.0, 5.0, color="#e0f2fe", alpha=0.45, zorder=0)
    ax2.axhline(0.0, color="#0f172a", lw=1.5, ls="--", zorder=2)
    ax2.axvline(5.0, color="#ca8a04", lw=1.4, ls="--", zorder=1)
    ax2.text(0.15, 0.35, "Equator (0° • f = 0)", fontsize=7.8, fontweight="bold", color="#0f172a")
    ax2.text(6.92, 4.35, "Equatorial Belt (|φ| ≤ 5°: Weak Coriolis Zone)", fontsize=7.3, color="#0369a1", fontweight="bold", ha="right")

    m1 = ax2.plot(x, tk[:, 0], "-s", color="#dc2626", lw=2.3, ms=6, label="Kaani Latitude (°N, NH)")
    m2 = ax2.plot(x, tb[:, 0], "-o", color="#7e22ce", lw=2.3, ms=6, label="Bertrand Latitude (°S, SH)")

    # Annotate Kaani's remarkable 1.50°N equatorial approach
    ax2.annotate(
        "1.50°N (~167 km from Eq.)",
        xy=(5, tk[5, 0]),
        xytext=(5.45, 3.35),
        ha="center",
        fontsize=7.5,
        fontweight="bold",
        color="#991b1b",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#fef2f2", edgecolor="#dc2626", lw=0.9),
        arrowprops=dict(arrowstyle="->", color="#991b1b", lw=1.1),
    )

    ax2.set_ylim(-10.5, 7.5)
    ax2.set_yticks([-10, -7.5, -5, -2.5, 0, 2.5, 5, 7.5])
    ax2.set_yticklabels(["10°S", "7.5°S", "5°S", "2.5°S", "0°", "2.5°N", "5°N", "7.5°N"], fontsize=8.4)
    ax2.set_xticks(x)
    ax2.set_xticklabels(short_lbls, fontsize=8.0)
    ax2.set_ylabel("Storm Center Latitude", fontsize=9.5, fontweight="bold", color="#0f172a")
    ax2.grid(True, linestyle=":", alpha=0.45, color="#cbd5e1")

    ax2_d = ax2.twinx()
    m3 = ax2_d.plot(x, sep_km, "-.D", color="#0d9488", lw=2.1, ms=5.5, label="Inter-Cyclone Separation (km)")
    ax2_d.set_ylim(850, 1450)
    ax2_d.set_ylabel("Geodesic Separation Distance (km)", fontsize=9.5, fontweight="bold", color="#0f766e")
    ax2_d.tick_params(axis="y", colors="#0f766e", labelsize=8.6)

    m_all = m1 + m2 + m3
    ax2.legend(
        m_all,
        [m.get_label() for m in m_all],
        loc="lower left",
        fontsize=7.5,
        frameon=True,
        facecolor="#ffffff",
        edgecolor="#cbd5e1",
        framealpha=0.95,
    )
    ax2.set_title("(b) Equatorial Latitude Straddling & Inter-Vortex Separation", fontsize=10.8, fontweight="bold", loc="left", pad=8)

    # Bottom footer below all content
    fig.text(
        0.5,
        0.02,
        "Source: 12-Hourly NOAA NCEP GFS 0.25° Operational Analyses (7–10 December 2026)  •  Geodesic Haversine Separation  •  EUMETSAT Meteosat-9 Case Study",
        ha="center",
        va="bottom",
        fontsize=9.0,
        fontweight="bold",
        color="#475569",
    )

    out_path = FIG_DIR / "03_bertrand_kaani_temporal_evolution.png"
    fig.savefig(out_path, dpi=350, facecolor="#ffffff")
    plt.close(fig)
    print(f"Saved Figure 3 -> {out_path}")
    return out_path


if __name__ == "__main__":
    main()
