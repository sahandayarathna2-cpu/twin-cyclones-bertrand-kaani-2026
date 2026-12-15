"""
High-Resolution Synoptic & Dynamical Analysis of Twin Tropical Cyclones
Bertrand (SH) and Kaani (NH) — Indian Ocean, Wednesday 9 December 2026 (12:00 UTC).

Data sources:
  - NOAA NCEP GFS 0.25° Operational Global Analysis (2026-12-09 12:00 UTC + 4-day track)
  - ECMWF IFS 0.25° Operational Global Analysis (2026-12-09 12:00 UTC)
  - EUMETSAT Meteosat-9 SEVIRI IODC (45.5°E) Visible/True-Color Imagery (9 Dec 2026)

Generates two publication-grade (350 DPI) figures:
  1. figures/01_bertrand_kaani_10m_wind_synoptic_analysis.png
  2. figures/02_bertrand_kaani_dynamical_quad_analysis.png
"""

from __future__ import annotations

from pathlib import Path
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from cartopy.mpl.ticker import LatitudeFormatter, LongitudeFormatter
import matplotlib as mpl
import matplotlib.colors as mcolors
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyBboxPatch, Wedge
import numpy as np
from PIL import Image
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "indian_ocean_20261209_12z.npz"
SAT_PATH = BASE_DIR / "data" / "meteosat9_20261209.jpg"
FIG_DIR = BASE_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Global typography & rendering styling
mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Arial", "Liberation Sans"],
        "axes.edgecolor": "#1e293b",
        "axes.linewidth": 1.1,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.18,
    }
)


def build_wind_colormap() -> tuple[mcolors.LinearSegmentedColormap, mcolors.Normalize]:
    """
    Construct a continuous, high-contrast WMO/NHC meteorological wind colormap
    spanning 0 to 240 km/h (0 to ~130 kt), accurately resolving calm trades up
    through Category-4 (>215 km/h) inner eyewalls.
    """
    stops = [
        (0.0, "#f8fbff"),    #   0 km/h - calm
        (10.0, "#bae6fd"),   #  10 km/h - light air
        (20.0, "#38bdf8"),   #  20 km/h - gentle breeze (cyan-blue)
        (32.0, "#0284c7"),   #  32 km/h - moderate trades (deep azure)
        (44.0, "#10b981"),   #  44 km/h - fresh monsoon/westerly surge (emerald)
        (56.0, "#84cc16"),   #  56 km/h - strong breeze (lime-green)
        (66.0, "#facc15"),   #  66 km/h - Tropical Storm threshold (~63 km/h / 34 kt, vivid yellow)
        (82.0, "#f97316"),   #  82 km/h - 44 kt (orange)
        (100.0, "#ef4444"),  # 100 km/h - Severe Tropical Storm (~54 kt, red)
        (120.0, "#b91c1c"),  # 120 km/h - Cat 1 Hurricane/Cyclone (~65 kt, Kaani peak, crimson)
        (145.0, "#db2777"),  # 145 km/h - Cat 1/2 transition (rose-magenta)
        (170.0, "#f43f5e"),  # 170 km/h - Cat 2 (~92 kt)
        (185.0, "#e879f9"),  # 185 km/h - Cat 3 Major Cyclone (~100 kt, bright orchid)
        (205.0, "#fae8ff"),  # 205 km/h - Intense inner eyewall highlight (~111 kt)
        (220.0, "#7e22ce"),  # 220 km/h - Cat 4 (~119 kt, Bertrand sustained peak, royal violet)
        (240.0, "#2e1065"),  # 240 km/h - Extreme Cat 4+ (~130 kt, midnight indigo)
    ]
    vmax = 240.0
    cdict_pts = [(v / vmax, col) for v, col in stops]
    cmap = mcolors.LinearSegmentedColormap.from_list("wmo_tc_wind", cdict_pts, N=512)
    cmap.set_over("#14002b")
    cmap.set_under("#ffffff")
    norm = mcolors.Normalize(vmin=0.0, vmax=vmax)
    return cmap, norm


def refine_grid(
    lats: np.ndarray, lons: np.ndarray, field: np.ndarray, ddeg: float = 0.05
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Bicubic-smooth upsampling from 0.25° NWP grid to 0.05° (~5.5 km) display grid."""
    fine_lats = np.arange(lats.min(), lats.max() + 1e-6, ddeg)
    fine_lons = np.arange(lons.min(), lons.max() + 1e-6, ddeg)
    interp = RegularGridInterpolator(
        (lats, lons), field.astype(np.float64), method="cubic", bounds_error=False, fill_value=None
    )
    LON_F, LAT_F = np.meshgrid(fine_lons, fine_lats)
    pts = np.column_stack([LAT_F.ravel(), LON_F.ravel()])
    out = interp(pts).reshape(LAT_F.shape)
    return fine_lats, fine_lons, out


def add_cartography(
    ax: plt.Axes,
    extent: tuple[float, float, float, float] = (40.0, 100.0, -20.0, 20.0),
    res: str = "10m",
    land_color: str = "#e6e8ec",
    coast_color: str = "#1e293b",
    border_color: str = "#64748b",
    step_lon: int = 5,
    step_lat: int = 5,
    label_size: int = 10,
) -> None:
    ax.set_extent(extent, crs=ccrs.PlateCarree())
    land = cfeature.NaturalEarthFeature("physical", "land", res, edgecolor="none", facecolor=land_color)
    lakes = cfeature.NaturalEarthFeature("physical", "lakes", "50m", edgecolor="#94a3b8", facecolor="#dbeafe")
    borders = cfeature.NaturalEarthFeature(
        "cultural", "admin_0_boundary_lines_land", "50m", edgecolor=border_color, facecolor="none"
    )
    coast = cfeature.NaturalEarthFeature("physical", "coastline", res, edgecolor=coast_color, facecolor="none")

    ax.add_feature(land, zorder=4)
    ax.add_feature(lakes, linewidth=0.35, zorder=4.2)
    ax.add_feature(borders, linewidth=0.55, linestyle="--", alpha=0.8, zorder=4.5)
    ax.add_feature(coast, linewidth=0.85, zorder=5)

    xticks = np.arange(
        np.ceil(extent[0] / step_lon) * step_lon,
        np.floor(extent[1] / step_lon) * step_lon + 0.1,
        step_lon,
    )
    yticks = np.arange(
        np.ceil(extent[2] / step_lat) * step_lat,
        np.floor(extent[3] / step_lat) * step_lat + 0.1,
        step_lat,
    )
    ax.set_xticks(xticks, crs=ccrs.PlateCarree())
    ax.set_yticks(yticks, crs=ccrs.PlateCarree())
    ax.xaxis.set_major_formatter(LongitudeFormatter(degree_symbol="°"))
    ax.yaxis.set_major_formatter(LatitudeFormatter(degree_symbol="°"))
    ax.tick_params(axis="both", labelsize=label_size, length=4, width=0.9, colors="#0f172a")

    gl = ax.gridlines(
        crs=ccrs.PlateCarree(),
        xlocs=xticks,
        ylocs=yticks,
        draw_labels=False,
        linewidth=0.45,
        color="#334155",
        alpha=0.28,
        linestyle=":",
        zorder=6,
    )
    return gl


def draw_tc_symbol(
    ax: plt.Axes, lon: float, lat: float, southern_hemisphere: bool, color: str = "#ffffff", size_deg: float = 0.72
) -> None:
    """Draw clean vector tropical cyclone eye + directional spiral markers."""
    halo = "#0f172a"
    ring = Circle(
        (lon, lat),
        radius=size_deg * 0.46,
        facecolor="none",
        edgecolor=halo,
        linewidth=2.8,
        transform=ccrs.PlateCarree(),
        zorder=11,
    )
    ring_fg = Circle(
        (lon, lat),
        radius=size_deg * 0.46,
        facecolor="none",
        edgecolor=color,
        linewidth=1.5,
        transform=ccrs.PlateCarree(),
        zorder=11.2,
    )
    dot = Circle(
        (lon, lat),
        radius=size_deg * 0.16,
        facecolor=color,
        edgecolor=halo,
        linewidth=1.0,
        transform=ccrs.PlateCarree(),
        zorder=11.3,
    )
    ax.add_patch(ring)
    ax.add_patch(ring_fg)
    ax.add_patch(dot)


def saffir_color(w_kt: float) -> str:
    if w_kt >= 113:
        return "#c026d3"  # Cat 4
    if w_kt >= 96:
        return "#ef4444"  # Cat 3
    if w_kt >= 83:
        return "#f97316"  # Cat 2
    if w_kt >= 64:
        return "#facc15"  # Cat 1
    if w_kt >= 34:
        return "#22d3ee"  # TS
    return "#94a3b8"      # TD


def add_geographic_labels(ax: plt.Axes, fontsize: float = 9.5) -> None:
    places = [
        (78.2, 14.5, "INDIA", 10.5, "bold", "#1e293b", False),
        (80.75, 7.75, "Sri\nLanka", 8.8, "bold", "#1e293b", False),
        (71.2, 3.8, "Maldives", 8.8, "bold", "#0f172a", True),
        (46.5, 6.2, "Somalia", 9.0, "bold", "#334155", False),
        (41.4, 1.4, "Kenya", 8.5, "bold", "#334155", False),
        (46.5, -16.6, "Madagascar", 8.8, "bold", "#334155", False),
        (97.7, 2.5, "Sumatra", 8.5, "bold", "#334155", False),
    ]
    for lon, lat, txt, fsz, fw, col, ocean_halo in places:
        halo_col = "#ffffff" if not ocean_halo else "#ffffff"
        halo_w = 2.4 if not ocean_halo else 3.0
        ax.text(
            lon,
            lat,
            txt,
            transform=ccrs.PlateCarree(),
            fontsize=fsz * (fontsize / 9.5),
            fontweight=fw,
            color=col,
            ha="center",
            va="center",
            zorder=9.5,
            path_effects=[pe.withStroke(linewidth=halo_w, foreground=halo_col, alpha=0.92)],
        )


def plot_figure_1_synoptic_wind(data: dict[str, np.ndarray]) -> Path:
    """
    Figure 1: Flagship High-Resolution 10 m Wind Speed, Streamlines, MSLP Isobars,
    and 4-Day Storm Tracks (NOAA GFS 0.25° Operational Analysis, 2026-12-09 12Z).
    """
    lats = data["lats"]
    lons = data["lons"]
    u10 = data["gfs_u10"]
    v10 = data["gfs_v10"]
    msl_hpa = data["gfs_msl"] / 100.0
    gust_kmh = data["gfs_gust"] * 3.6

    # High-res 0.05° bicubic grid for smooth shading & contours
    f_lats, f_lons, u10_f = refine_grid(lats, lons, u10, ddeg=0.05)
    _, _, v10_f = refine_grid(lats, lons, v10, ddeg=0.05)
    _, _, msl_f = refine_grid(lats, lons, msl_hpa, ddeg=0.05)
    wspd_kmh = np.hypot(u10_f, v10_f) * 3.6

    # Locate exact 12Z centers on refined grid
    LON_F, LAT_F = np.meshgrid(f_lons, f_lats)
    sh_mask = (LAT_F >= -14.0) & (LAT_F <= -2.0) & (LON_F >= 72.0) & (LON_F <= 86.0)
    bi, bj = np.unravel_index(np.argmin(np.where(sh_mask, msl_f, np.inf)), msl_f.shape)
    b_lat, b_lon, b_msl = f_lats[bi], f_lons[bj], msl_f[bi, bj]
    b_box = (np.abs(LAT_F - b_lat) <= 2.5) & (np.abs(LON_F - b_lon) <= 2.5)
    b_vmax = wspd_kmh[b_box].max()

    LON_R, LAT_R = np.meshgrid(lons, lats)
    b_box_r = (np.abs(LAT_R - b_lat) <= 2.5) & (np.abs(LON_R - b_lon) <= 2.5)
    b_gmax = gust_kmh[b_box_r].max()

    nh_mask = (LAT_F >= 0.3) & (LAT_F <= 7.0) & (LON_F >= 72.0) & (LON_F <= 86.0)
    ki, kj = np.unravel_index(np.argmin(np.where(nh_mask, msl_f, np.inf)), msl_f.shape)
    k_lat, k_lon, k_msl = f_lats[ki], f_lons[kj], msl_f[ki, kj]
    k_box = (np.abs(LAT_F - k_lat) <= 2.5) & (np.abs(LON_F - k_lon) <= 2.5)
    k_vmax = wspd_kmh[k_box].max()
    k_box_r = (np.abs(LAT_R - k_lat) <= 2.5) & (np.abs(LON_R - k_lon) <= 2.5)
    k_gmax = gust_kmh[k_box_r].max()

    fig = plt.figure(figsize=(14.2, 10.6), dpi=350, facecolor="#ffffff")
    gs = fig.add_gridspec(2, 1, height_ratios=[20.5, 1.35], hspace=0.13)
    ax = fig.add_subplot(gs[0], projection=ccrs.PlateCarree())
    cax = fig.add_subplot(gs[1])

    extent = (40.0, 100.0, -20.5, 20.5)
    add_cartography(ax, extent=extent, res="10m", land_color="#e5e7eb", label_size=10.5)

    cmap, norm = build_wind_colormap()
    pcm = ax.pcolormesh(
        f_lons,
        f_lats,
        wspd_kmh,
        cmap=cmap,
        norm=norm,
        shading="auto",
        transform=ccrs.PlateCarree(),
        zorder=1,
        rasterized=True,
    )

    # Smooth MSLP isobars (hPa)
    msl_smooth = gaussian_filter(msl_f, sigma=2.2)
    isobar_levels = [940, 956, 972, 984, 992, 998, 1002, 1006, 1010, 1014]
    cs = ax.contour(
        f_lons,
        f_lats,
        msl_smooth,
        levels=isobar_levels,
        colors="#ffffff",
        linewidths=0.85,
        alpha=0.72,
        transform=ccrs.PlateCarree(),
        zorder=2.4,
    )
    cs_dark = ax.contour(
        f_lons,
        f_lats,
        msl_smooth,
        levels=[998, 1002, 1006, 1010, 1014],
        colors="#0f172a",
        linewidths=0.45,
        alpha=0.42,
        transform=ccrs.PlateCarree(),
        zorder=2.5,
    )
    clbls = ax.clabel(cs_dark, levels=[1002, 1006, 1010, 1014], fmt="%d hPa", fontsize=7.5, inline_spacing=4)
    for txt in clbls:
        txt.set_path_effects([pe.withStroke(linewidth=2.0, foreground="#ffffff", alpha=0.85)])

    # 10 m Wind Streamlines on regular 0.25° grid (variable width with wind speed)
    spd_025 = np.hypot(u10, v10) * 3.6
    lw = 0.55 + 1.05 * np.clip(spd_025 / 140.0, 0.0, 1.0)
    ax.streamplot(
        lons,
        lats,
        u10,
        v10,
        color="#090d16",
        linewidth=lw,
        density=(2.15, 1.85),
        arrowsize=1.05,
        arrowstyle="-|>",
        minlength=0.12,
        transform=ccrs.PlateCarree(),
        zorder=3.2,
    )

    # Prominent Equator (0°) reference line
    ax.axhline(0.0, color="#0f172a", linewidth=2.6, linestyle="--", alpha=0.45, zorder=6.4)
    ax.axhline(0.0, color="#ffffff", linewidth=1.6, linestyle="--", alpha=0.96, zorder=6.5)
    ax.text(
        48.5,
        0.58,
        "Equator (0°)",
        transform=ccrs.PlateCarree(),
        fontsize=10.8,
        fontweight="bold",
        fontstyle="italic",
        color="#ffffff",
        ha="center",
        va="bottom",
        zorder=9.5,
        path_effects=[pe.withStroke(linewidth=3.0, foreground="#0f172a")],
    )

    # Equatorial Westerly Wind Burst callout badge along 0°
    ax.text(
        66.5,
        -0.62,
        "Equatorial Westerly Wind Burst  →",
        transform=ccrs.PlateCarree(),
        fontsize=8.8,
        fontweight="bold",
        color="#fef08a",
        ha="center",
        va="top",
        zorder=9.5,
        path_effects=[pe.withStroke(linewidth=2.8, foreground="#0f172a")],
    )

    # Meteosat-9 Sub-Satellite Point marker at (0°, 45.5°E)
    ax.scatter(
        [45.5],
        [0.0],
        s=75,
        marker="D",
        facecolor="#38bdf8",
        edgecolor="#0f172a",
        linewidth=1.3,
        transform=ccrs.PlateCarree(),
        zorder=10.5,
    )
    ax.text(
        45.5,
        -1.35,
        "Meteosat-9 IODC\n(45.5°E, 36,000 km)",
        transform=ccrs.PlateCarree(),
        fontsize=7.7,
        fontweight="bold",
        color="#e0f2fe",
        ha="center",
        va="top",
        zorder=10.5,
        path_effects=[pe.withStroke(linewidth=2.5, foreground="#0f172a")],
    )

    # Plot 4-day 12-hourly operational tracks (7–10 Dec 2026) if available
    if "track_bertrand" in data and len(data["track_bertrand"]) > 1:
        tb = data["track_bertrand"]
        tk = data["track_kaani"]
        tl = data["track_labels"]

        for trk in (tb, tk):
            ax.plot(
                trk[:, 1],
                trk[:, 0],
                color="#0f172a",
                linewidth=2.6,
                linestyle="-",
                alpha=0.85,
                transform=ccrs.PlateCarree(),
                zorder=8.0,
            )
            ax.plot(
                trk[:, 1],
                trk[:, 0],
                color="#ffffff",
                linewidth=1.2,
                linestyle="-",
                alpha=0.95,
                transform=ccrs.PlateCarree(),
                zorder=8.1,
            )
            for idx_pt in range(len(trk)):
                pt_lat, pt_lon, _, pt_kt = trk[idx_pt]
                ax.scatter(
                    [pt_lon],
                    [pt_lat],
                    s=34,
                    facecolor=saffir_color(float(pt_kt)),
                    edgecolor="#0f172a",
                    linewidth=0.9,
                    transform=ccrs.PlateCarree(),
                    zorder=8.5,
                )

        # Label start & end dates on Bertrand track cleanly
        ax.text(
            tb[0, 1] + 0.65,
            tb[0, 0] + 0.35,
            str(tl[0]),
            transform=ccrs.PlateCarree(),
            fontsize=7.3,
            fontweight="bold",
            color="#ffffff",
            ha="left",
            va="bottom",
            zorder=9.2,
            path_effects=[pe.withStroke(linewidth=2.2, foreground="#0f172a")],
        )
        ax.text(
            tb[-1, 1] - 0.65,
            tb[-1, 0] - 0.45,
            str(tl[-1]),
            transform=ccrs.PlateCarree(),
            fontsize=7.3,
            fontweight="bold",
            color="#ffffff",
            ha="right",
            va="top",
            zorder=9.2,
            path_effects=[pe.withStroke(linewidth=2.2, foreground="#0f172a")],
        )

    # Highlight 12Z 9 Dec storm centers
    draw_tc_symbol(ax, b_lon, b_lat, southern_hemisphere=True, color="#ffffff", size_deg=0.85)
    draw_tc_symbol(ax, k_lon, k_lat, southern_hemisphere=False, color="#ffffff", size_deg=0.75)

    add_geographic_labels(ax, fontsize=9.6)

    # Callout Card 1: Cyclone Kaani (Northern Hemisphere, Counter-Clockwise)
    kaani_text = (
        f"Cyclone Kaani  (NH • CCW ↺)\n"
        f"Center: {abs(k_lat):.2f}°N, {k_lon:.2f}°E  |  MSLP: {k_msl:.0f} hPa\n"
        f"EUMETSAT Bulletin: 45 kt (83 km/h), gusts 55 kt\n"
        f"GFS 12Z Core: {k_vmax/1.852:.0f} kt ({k_vmax:.0f} km/h), gusts {k_gmax:.0f} km/h"
    )
    ax.annotate(
        kaani_text,
        xy=(k_lon, k_lat),
        xycoords=ccrs.PlateCarree()._as_mpl_transform(ax),
        xytext=(59.2, 12.6),
        textcoords=ccrs.PlateCarree()._as_mpl_transform(ax),
        ha="center",
        va="center",
        fontsize=8.7,
        linespacing=1.32,
        color="#0f172a",
        bbox=dict(
            boxstyle="round,pad=0.52,rounding_size=0.35",
            facecolor="#ffffff",
            edgecolor="#dc2626",
            linewidth=1.8,
            alpha=0.96,
        ),
        arrowprops=dict(
            arrowstyle="wedge,tail_width=0.45",
            facecolor="#ffffff",
            edgecolor="#0f172a",
            linewidth=1.2,
            shrinkA=0,
            shrinkB=6,
        ),
        zorder=12,
    )

    # Callout Card 2: Intense Tropical Cyclone Bertrand (Southern Hemisphere, Clockwise)
    bertrand_text = (
        f"Intense Cyclone Bertrand  (SH • CW ↻)\n"
        f"Center: {abs(b_lat):.2f}°S, {b_lon:.2f}°E  |  MSLP: {b_msl:.0f} hPa\n"
        f"EUMETSAT Bulletin: >120 kt (>220 km/h, Cat 4)\n"
        f"GFS 12Z Core: {b_vmax/1.852:.0f} kt ({b_vmax:.0f} km/h), gusts {b_gmax:.0f} km/h"
    )
    ax.annotate(
        bertrand_text,
        xy=(b_lon, b_lat),
        xycoords=ccrs.PlateCarree()._as_mpl_transform(ax),
        xytext=(88.8, -14.8),
        textcoords=ccrs.PlateCarree()._as_mpl_transform(ax),
        ha="center",
        va="center",
        fontsize=8.7,
        linespacing=1.32,
        color="#0f172a",
        bbox=dict(
            boxstyle="round,pad=0.52,rounding_size=0.35",
            facecolor="#ffffff",
            edgecolor="#7e22ce",
            linewidth=1.8,
            alpha=0.96,
        ),
        arrowprops=dict(
            arrowstyle="wedge,tail_width=0.45",
            facecolor="#ffffff",
            edgecolor="#0f172a",
            linewidth=1.2,
            shrinkA=0,
            shrinkB=7,
        ),
        zorder=12,
    )

    # Compact Track Intensity Legend in bottom-left ocean corner
    legend_handles = [
        Line2D([0], [0], color="#0f172a", lw=2.0, label="7–10 Dec 12h Track"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#22d3ee", markeredgecolor="#0f172a", markersize=6.5, label="TS (34–63 kt)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#facc15", markeredgecolor="#0f172a", markersize=6.5, label="Cat 1–2 (64–95 kt)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#ef4444", markeredgecolor="#0f172a", markersize=6.5, label="Cat 3 (96–112 kt)"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="#c026d3", markeredgecolor="#0f172a", markersize=6.5, label="Cat 4 (≥113 kt)"),
    ]
    leg = ax.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.485, 0.014),
        frameon=True,
        facecolor="#ffffff",
        edgecolor="#334155",
        framealpha=0.95,
        fontsize=7.8,
        ncol=5,
        borderpad=0.45,
        columnspacing=0.9,
        handletextpad=0.4,
    )
    leg.set_zorder(13)

    # Title block (clean top header; source/attribution moved below all content)
    ax.set_title(
        "10 m Sustained Wind Speed, Streamlines & Mean Sea Level Pressure\n",
        fontsize=17.5,
        fontweight="bold",
        color="#0f172a",
        pad=8,
    )
    ax.text(
        0.5,
        1.012,
        "Twin Tropical Cyclones Bertrand (SH) & Kaani (NH), Indian Ocean  •  Valid: Wed 9 Dec 2026 12:00 UTC",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=11.8,
        fontweight="bold",
        color="#1e293b",
    )

    # Dual-unit horizontal colorbar (km/h bottom, knots & Saffir-Simpson thresholds top)
    cb = fig.colorbar(pcm, cax=cax, orientation="horizontal", extend="max")
    kmh_ticks = np.arange(0, 241, 20)
    cb.set_ticks(kmh_ticks)
    cb.ax.tick_params(labelsize=9.8, length=4, width=0.9, colors="#0f172a")
    cb.set_label("10 m Sustained Wind Speed (km/h)", fontsize=11.2, fontweight="bold", color="#0f172a", labelpad=5)

    ax_kt = cb.ax.twiny()
    ax_kt.set_xlim(0.0, 240.0)
    kt_marks = [
        (0, "0 kt"),
        (37.04, "20 kt"),
        (62.97, "34 kt (TS)"),
        (92.60, "50 kt"),
        (118.53, "64 kt (Cat 1)"),
        (153.72, "83 kt (Cat 2)"),
        (177.79, "96 kt (Cat 3)"),
        (209.28, "113 kt (Cat 4)"),
        (240.0, "130 kt"),
    ]
    ax_kt.set_xticks([m[0] for m in kt_marks])
    ax_kt.set_xticklabels([m[1] for m in kt_marks], fontsize=8.3, color="#334155", fontweight="bold")
    ax_kt.tick_params(length=3, width=0.8, colors="#334155")

    # Bottom footer below all content (aligned with left/right edges of colorbar & map)
    cax.text(
        0.0,
        -1.55,
        "Source: NOAA NCEP GFS 0.25° Operational Analysis (0.05° bicubic refinement)  |  Isobars: MSLP (hPa)",
        transform=cax.transAxes,
        ha="left",
        va="top",
        fontsize=8.8,
        color="#475569",
    )
    cax.text(
        1.0,
        -1.55,
        "EUMETSAT Meteosat-9 IODC (45.5°E) Event Study",
        transform=cax.transAxes,
        ha="right",
        va="top",
        fontsize=8.8,
        fontweight="bold",
        color="#475569",
    )

    out_file = FIG_DIR / "01_bertrand_kaani_10m_wind_synoptic_analysis.png"
    fig.savefig(out_file, dpi=350, facecolor="#ffffff")
    plt.close(fig)
    print(f"Saved Figure 1 -> {out_file}")
    return out_file


def plot_figure_2_dynamical_quad(data: dict[str, np.ndarray]) -> Path:
    """
    Figure 2: 4-Panel (2x2) Multi-Sensor & Dynamical Diagnostic Suite:
      (a) Meteosat-9 SEVIRI True-Color Imagery with Synoptic Annotation
      (b) 850 hPa Relative Vorticity (Coriolis Mirror-Spin Dipole) & 850 hPa Wind Vectors
      (c) Precipitable Water (PWAT, mm), Equatorial Westerly Wind Burst & 200 hPa Outflow
      (d) Cross-Equatorial Meridional Transect (16°S -> 10°N) of Wind Speed, Zonal Flow & MSLP
    """
    lats = data["lats"]
    lons = data["lons"]
    LON, LAT = np.meshgrid(lons, lats)

    fig = plt.figure(figsize=(16.8, 12.2), dpi=350, facecolor="#f8fafc")
    gs = fig.add_gridspec(2, 2, hspace=0.24, wspace=0.16, left=0.045, right=0.965, top=0.922, bottom=0.082)

    fig.suptitle(
        "Equatorial Twin Tropical Cyclones Bertrand & Kaani — Multi-Layer Synoptic & Dynamical Analysis",
        fontsize=17.5,
        fontweight="bold",
        color="#0f172a",
        y=0.968,
    )
    # Bottom footer below all content
    fig.text(
        0.5,
        0.016,
        "Wednesday 9 December 2026, 12:00 UTC  •  EUMETSAT Meteosat-9 SEVIRI (45.5°E)  +  ECMWF IFS 0.25° & NOAA GFS 0.25° Operational Analyses",
        ha="center",
        va="bottom",
        fontsize=10.6,
        fontweight="bold",
        color="#334155",
    )

    # -------------------------------------------------------------------------
    # PANEL (a): Meteosat-9 SEVIRI Satellite Scene
    # -------------------------------------------------------------------------
    ax_a = fig.add_subplot(gs[0, 0])
    if SAT_PATH.exists():
        sat_img = Image.open(SAT_PATH)
        ax_a.imshow(sat_img, aspect="auto")
        w_px, h_px = sat_img.size

        # Equator approximate y-position across Meteosat-9 crop (~51% from top)
        eq_y = h_px * 0.505
        ax_a.axhline(eq_y, color="#38bdf8", linewidth=1.6, linestyle="--", alpha=0.88)
        ax_a.text(
            w_px * 0.16,
            eq_y - h_px * 0.018,
            "Approx. Equator (0°)",
            fontsize=8.8,
            fontweight="bold",
            fontstyle="italic",
            color="#e0f2fe",
            ha="center",
            va="bottom",
            path_effects=[pe.withStroke(linewidth=2.5, foreground="#0f172a")],
        )

        # Annotate Kaani & Bertrand cloud structures without covering the eyes
        ax_a.annotate(
            "Cyclone Kaani (NH)\nCCW Spiral Bands ↺\n45–55 kt (intensifying)",
            xy=(w_px * 0.585, h_px * 0.39),
            xytext=(w_px * 0.33, h_px * 0.22),
            fontsize=8.3,
            fontweight="bold",
            color="#ffffff",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#0f172a", edgecolor="#38bdf8", alpha=0.84, lw=1.3),
            arrowprops=dict(arrowstyle="->", color="#38bdf8", lw=1.5),
        )
        ax_a.annotate(
            "Intense Cyclone Bertrand (SH)\nClear Pinhole Eye • CW Spin ↻\n>120 kt (>220 km/h, Cat 4)",
            xy=(w_px * 0.620, h_px * 0.642),
            xytext=(w_px * 0.81, h_px * 0.84),
            fontsize=8.3,
            fontweight="bold",
            color="#ffffff",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#0f172a", edgecolor="#f472b6", alpha=0.86, lw=1.3),
            arrowprops=dict(arrowstyle="->", color="#f472b6", lw=1.5),
        )
        # Landform markers on satellite image
        for px_x, px_y, lbl in [
            (w_px * 0.08, h_px * 0.26, "Horn of Africa\n(Somalia)"),
            (w_px * 0.58, h_px * 0.08, "S. India"),
            (w_px * 0.09, h_px * 0.90, "Madagascar"),
        ]:
            ax_a.text(
                px_x,
                px_y,
                lbl,
                fontsize=7.8,
                fontweight="bold",
                color="#fef9c3",
                ha="center",
                va="center",
                path_effects=[pe.withStroke(linewidth=2.4, foreground="#0f172a")],
            )
    ax_a.set_xticks([])
    ax_a.set_yticks([])
    ax_a.set_title(
        "(a) EUMETSAT Meteosat-9 SEVIRI Visible/True-Color View (45.5°E, 36,000 km)",
        fontsize=11.0,
        fontweight="bold",
        color="#0f172a",
        loc="left",
        pad=7,
    )

    # -------------------------------------------------------------------------
    # PANEL (b): 850 hPa Relative Vorticity Dipole (Coriolis Opposite-Spin Proof)
    # -------------------------------------------------------------------------
    ax_b = fig.add_subplot(gs[0, 1], projection=ccrs.PlateCarree())
    ext_zoom = (52.0, 96.0, -18.0, 14.0)
    add_cartography(ax_b, extent=ext_zoom, res="50m", land_color="#e2e8f0", step_lon=10, step_lat=5, label_size=8.8)

    # Compute relative vorticity from GFS 850 hPa winds (or ECMWF vo850); blend/use GFS relative vorticity = absv - f
    omega = 7.292115e-5
    f_cor = 2.0 * omega * np.sin(np.deg2rad(LAT))
    if "gfs_absv850" in data:
        rel_vo = (data["gfs_absv850"] - f_cor) * 1e5
        u850, v850 = data["gfs_u850"], data["gfs_v850"]
    else:
        rel_vo = data["vo850"] * 1e5
        u850, v850 = data["u850"], data["v850"]

    fl_b, fn_b, vo_fine = refine_grid(lats, lons, gaussian_filter(rel_vo, sigma=0.7), ddeg=0.08)
    vo_levels = np.linspace(-36, 36, 37)
    cf_b = ax_b.contourf(
        fn_b,
        fl_b,
        np.clip(vo_fine, -36, 36),
        levels=vo_levels,
        cmap="RdBu_r",
        extend="both",
        transform=ccrs.PlateCarree(),
        zorder=1.5,
    )

    # 850 hPa wind vectors (subsampled cleanly)
    step = 6  # every 1.5°
    sub = (lats >= -17.5) & (lats <= 13.5)
    sub_x = (lons >= 53.0) & (lons <= 95.0)
    qv_b = ax_b.quiver(
        lons[sub_x][::step],
        lats[sub][::step],
        u850[np.ix_(sub, sub_x)][::step, ::step],
        v850[np.ix_(sub, sub_x)][::step, ::step],
        color="#0f172a",
        scale=360,
        width=0.0028,
        headwidth=3.6,
        alpha=0.82,
        transform=ccrs.PlateCarree(),
        zorder=3.2,
    )
    ax_b.quiverkey(
        qv_b,
        0.90,
        1.03,
        20,
        "20 m/s",
        labelpos="E",
        coordinates="axes",
        fontproperties={"size": 7.8, "weight": "bold"},
    )

    ax_b.axhline(0.0, color="#0f172a", linewidth=1.5, linestyle="--", zorder=6.5)
    ax_b.text(
        59.5,
        1.0,
        "NH Cyclonic: +ζ > 0 (CCW ↺)",
        transform=ccrs.PlateCarree(),
        fontsize=8.3,
        fontweight="bold",
        color="#991b1b",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#ffffff", edgecolor="#dc2626", alpha=0.9),
        zorder=9,
    )
    ax_b.text(
        59.5,
        -2.7,
        "SH Cyclonic: −ζ < 0 (CW ↻)",
        transform=ccrs.PlateCarree(),
        fontsize=8.3,
        fontweight="bold",
        color="#1e3a8a",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#ffffff", edgecolor="#2563eb", alpha=0.9),
        zorder=9,
    )
    cb_b = fig.colorbar(cf_b, ax=ax_b, orientation="vertical", pad=0.02, fraction=0.038, ticks=[-35, -20, -10, 0, 10, 20, 35])
    cb_b.set_label(r"850 hPa Relative Vorticity $\zeta_{850}$ ($10^{-5}\ \mathrm{s}^{-1}$)", fontsize=8.8, fontweight="semibold")
    cb_b.ax.tick_params(labelsize=8.2)
    ax_b.set_title(
        "(b) 850 hPa Relative Vorticity Dipole & Cyclonic Flow",
        fontsize=10.6,
        fontweight="bold",
        color="#0f172a",
        loc="left",
        pad=7,
    )

    # -------------------------------------------------------------------------
    # PANEL (c): Total Precipitable Water (PWAT), Equatorial WWB & 200 hPa Outflow
    # -------------------------------------------------------------------------
    ax_c = fig.add_subplot(gs[1, 0], projection=ccrs.PlateCarree())
    add_cartography(ax_c, extent=ext_zoom, res="50m", land_color="#d1d5db", step_lon=10, step_lat=5, label_size=8.8)

    pwat = data["gfs_pwat"] if "gfs_pwat" in data else data["tcwv"]
    fl_c, fn_c, pwat_fine = refine_grid(lats, lons, pwat, ddeg=0.08)
    pw_levels = np.linspace(25, 75, 26)
    cf_c = ax_c.contourf(
        fn_c,
        fl_c,
        pwat_fine,
        levels=pw_levels,
        cmap="YlGnBu",
        extend="both",
        transform=ccrs.PlateCarree(),
        zorder=1.5,
    )

    # Highlight Equatorial Westerly Wind Burst isotachs (u10 >= 8, 12, 16 m/s) in warm coral/magenta
    _, _, u10_c = refine_grid(lats, lons, gaussian_filter(data["gfs_u10"], sigma=1.0), ddeg=0.08)
    cs_wwb = ax_c.contour(
        fn_c,
        fl_c,
        u10_c,
        levels=[8.0, 12.0, 16.0],
        colors=["#fb923c", "#ef4444", "#e879f9"],
        linewidths=[1.25, 1.6, 2.0],
        linestyles="-",
        transform=ccrs.PlateCarree(),
        zorder=2.8,
    )
    cl_w = ax_c.clabel(cs_wwb, fmt="u=%d m/s", fontsize=7.2, inline_spacing=3)
    for t in cl_w:
        t.set_path_effects([pe.withStroke(linewidth=2.0, foreground="#ffffff")])

    # 200 hPa Upper-Level Divergent Outflow Vectors
    u200 = data["gfs_u200"] if "gfs_u200" in data else data["u200"]
    v200 = data["gfs_v200"] if "gfs_v200" in data else data["v200"]
    step2 = 7
    qv_c = ax_c.quiver(
        lons[sub_x][::step2],
        lats[sub][::step2],
        u200[np.ix_(sub, sub_x)][::step2, ::step2],
        v200[np.ix_(sub, sub_x)][::step2, ::step2],
        color="#0f172a",
        scale=480,
        width=0.0028,
        headwidth=3.6,
        alpha=0.78,
        transform=ccrs.PlateCarree(),
        zorder=3.4,
    )
    ax_c.quiverkey(
        qv_c,
        0.90,
        1.03,
        25,
        "25 m/s",
        labelpos="E",
        coordinates="axes",
        fontproperties={"size": 7.8, "weight": "bold"},
    )

    # Draw meridional cross-section line along twin-vortex axis (78.8°E -> 79.5°E)
    ax_c.plot([79.5, 78.75], [-16.0, 10.0], color="#fde047", linewidth=2.6, linestyle="-.", transform=ccrs.PlateCarree(), zorder=8)
    ax_c.text(
        83.8,
        -15.2,
        "← Transect A–A' (Panel d)",
        transform=ccrs.PlateCarree(),
        fontsize=7.8,
        fontweight="bold",
        color="#fef08a",
        path_effects=[pe.withStroke(linewidth=2.5, foreground="#0f172a")],
        zorder=9,
    )
    ax_c.axhline(0.0, color="#ffffff", linewidth=1.3, linestyle="--", zorder=6.5)

    cb_c = fig.colorbar(cf_c, ax=ax_c, orientation="vertical", pad=0.02, fraction=0.038, ticks=[25, 35, 45, 55, 65, 75])
    cb_c.set_label("Total Precipitable Water (mm)", fontsize=8.8, fontweight="semibold")
    cb_c.ax.tick_params(labelsize=8.2)
    ax_c.set_title(
        "(c) Precipitable Water, Westerly Burst & 200 hPa Outflow",
        fontsize=10.6,
        fontweight="bold",
        color="#0f172a",
        loc="left",
        pad=7,
    )

    # -------------------------------------------------------------------------
    # PANEL (d): Cross-Equatorial Meridional Transect A–A' (16°S to 10°N)
    # -------------------------------------------------------------------------
    ax_d = fig.add_subplot(gs[1, 1])
    ax_d.set_facecolor("#ffffff")

    # Build transect A–A' passing directly through Bertrand (-7.75°, 79.50°E) and Kaani (+1.50°, 78.75°E)
    t_lats = np.linspace(-16.0, 10.0, 261)
    t_lons = np.interp(t_lats, [-7.75, 1.50], [79.50, 78.75])
    pts_t = np.column_stack([t_lats, t_lons])

    def sample_transect(arr: np.ndarray) -> np.ndarray:
        itp = RegularGridInterpolator((lats, lons), arr.astype(np.float64), method="cubic")
        return itp(pts_t)

    gfs_spd_t = np.hypot(sample_transect(data["gfs_u10"]), sample_transect(data["gfs_v10"])) * 3.6
    gfs_gust_t = sample_transect(data["gfs_gust"]) * 3.6
    gfs_u10_t = sample_transect(data["gfs_u10"]) * 3.6
    gfs_msl_t = sample_transect(data["gfs_msl"]) / 100.0
    ifs_spd_t = np.hypot(sample_transect(data["u10"]), sample_transect(data["v10"])) * 3.6

    # Shade Southern vs Northern Hemisphere lightly
    ax_d.axvspan(-16.0, 0.0, color="#fdf4ff", alpha=0.55, zorder=0)
    ax_d.axvspan(0.0, 10.0, color="#eff6ff", alpha=0.55, zorder=0)
    ax_d.axvline(0.0, color="#0f172a", linewidth=1.5, linestyle="--", zorder=2)

    l1 = ax_d.plot(t_lats, gfs_gust_t, color="#f43f5e", lw=1.4, ls=":", label="GFS 10 m Wind Gust (km/h)", zorder=4)
    l2 = ax_d.plot(t_lats, gfs_spd_t, color="#7e22ce", lw=2.4, label="GFS 10 m Sustained Wind (km/h)", zorder=5)
    l3 = ax_d.plot(t_lats, ifs_spd_t, color="#0284c7", lw=1.8, ls="-.", label="ECMWF IFS 0.25° 10 m Wind (km/h)", zorder=4.5)
    l4 = ax_d.plot(t_lats, np.maximum(gfs_u10_t, 0.0), color="#d97706", lw=1.6, alpha=0.9, label="Westerly Component +u10 (km/h)", zorder=3.5)
    ax_d.fill_between(t_lats, 0, gfs_spd_t, color="#a855f7", alpha=0.13, zorder=1)

    # Saffir-Simpson reference thresholds
    ax_d.axhline(63.0, color="#64748b", lw=0.8, ls="--", alpha=0.6)
    ax_d.text(-15.7, 65.5, "TS (63 km/h)", fontsize=7.3, color="#475569", fontweight="semibold")
    ax_d.axhline(119.0, color="#64748b", lw=0.8, ls="--", alpha=0.6)
    ax_d.text(-15.7, 121.5, "Cat 1 (119 km/h)", fontsize=7.3, color="#475569", fontweight="semibold")
    ax_d.axhline(209.0, color="#64748b", lw=0.8, ls="--", alpha=0.6)
    ax_d.text(-15.7, 211.5, "Cat 4 (209 km/h)", fontsize=7.3, color="#475569", fontweight="semibold")

    ax_d.set_xlim(-16.0, 10.0)
    ax_d.set_ylim(0, 255)
    xt = [-15, -10, -7.75, -5, 0, 1.5, 5, 10]
    xt_lbl = ["15°S", "10°S", "7.8°S\n(Bertrand)", "5°S", "0°\n(Eq.)", "1.5°N\n(Kaani)", "5°N", "10°N"]
    ax_d.set_xticks(xt)
    ax_d.set_xticklabels(xt_lbl, fontsize=8.1)
    ax_d.set_ylabel("Wind Speed / Westerly Flow (km/h)", fontsize=9.5, fontweight="bold", color="#581c87")
    ax_d.tick_params(axis="y", labelsize=8.8, colors="#581c87")
    ax_d.grid(True, linestyle=":", alpha=0.45, color="#94a3b8")

    # Twin axis for MSLP (hPa)
    ax_d2 = ax_d.twinx()
    l5 = ax_d2.plot(t_lats, gfs_msl_t, color="#0f172a", lw=2.1, ls="-", label="GFS Mean Sea Level Pressure (hPa)", zorder=6)
    ax_d2.set_ylim(925, 1020)
    ax_d2.set_ylabel("Mean Sea Level Pressure (hPa)", fontsize=9.5, fontweight="bold", color="#0f172a")
    ax_d2.tick_params(axis="y", labelsize=8.8, colors="#0f172a")

    # Annotate minimum pressures cleanly
    b_idx = int(np.argmin(gfs_msl_t[t_lats < 0]))
    ax_d2.annotate(
        f"Bertrand Eye\n{gfs_msl_t[b_idx]:.1f} hPa",
        xy=(t_lats[b_idx], gfs_msl_t[b_idx]),
        xytext=(-12.6, 938),
        fontsize=8.0,
        fontweight="bold",
        color="#0f172a",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#fae8ff", edgecolor="#7e22ce", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#0f172a", lw=1.1),
    )
    nh_sub_idx = np.where(t_lats > 0)[0]
    k_idx = nh_sub_idx[int(np.argmin(gfs_msl_t[nh_sub_idx]))]
    ax_d2.annotate(
        f"Kaani Core\n{gfs_msl_t[k_idx]:.1f} hPa",
        xy=(t_lats[k_idx], gfs_msl_t[k_idx]),
        xytext=(5.1, 976),
        fontsize=8.0,
        fontweight="bold",
        color="#0f172a",
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#dbeafe", edgecolor="#0284c7", lw=1.1),
        arrowprops=dict(arrowstyle="->", color="#0f172a", lw=1.1),
    )

    lines = l2 + l1 + l3 + l4 + l5
    labels = [ln.get_label() for ln in lines]
    ax_d.legend(
        lines,
        labels,
        loc="center",
        bbox_to_anchor=(0.515, 0.72),
        fontsize=7.2,
        frameon=True,
        facecolor="#ffffff",
        edgecolor="#cbd5e1",
        framealpha=0.97,
    )
    ax_d.set_title(
        "(d) Cross-Equatorial Meridional Transect A–A' (Bertrand Eye → Equator → Kaani Core)",
        fontsize=11.0,
        fontweight="bold",
        color="#0f172a",
        loc="left",
        pad=7,
    )

    out_file = FIG_DIR / "02_bertrand_kaani_dynamical_quad_analysis.png"
    fig.savefig(out_file, dpi=350, facecolor="#f8fafc")
    plt.close(fig)
    print(f"Saved Figure 2 -> {out_file}")
    return out_file


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing dataset {DATA_PATH}; run fetch_data.py first.")
    raw = np.load(DATA_PATH, allow_pickle=True)
    data = {k: raw[k] for k in raw.files}
    plot_figure_1_synoptic_wind(data)
    plot_figure_2_dynamical_quad(data)


if __name__ == "__main__":
    main()
