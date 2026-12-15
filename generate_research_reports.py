"""
Generate a publication-grade Academic Research Manuscript in both Microsoft Word (.docx)
and Typeset Journal PDF (.pdf) formats strictly following "THE FISH MODEL"
(Anatomy of a Paper: Abstract -> Introduction -> Methodology -> Results ->
Discussion -> Conclusion -> References).

Outputs:
  - reports/Twin_Cyclones_Bertrand_Kaani_Academic_Paper.docx
  - reports/Twin_Cyclones_Bertrand_Kaani_Academic_Paper.pdf
  (Also updates Twin_Cyclones_Bertrand_Kaani_Mini_Research_Report.docx/.pdf for continuity)
"""

from __future__ import annotations

import shutil
from pathlib import Path
from PIL import Image as PILImage

# --- Word (.docx) imports ---
import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

# --- PDF (ReportLab) imports ---
import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image as RLImage,
    KeepTogether,
    NextPageTemplate,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "figures"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

FIG1_PATH = FIG_DIR / "01_bertrand_kaani_10m_wind_synoptic_analysis.png"
FIG2_PATH = FIG_DIR / "02_bertrand_kaani_dynamical_quad_analysis.png"
FIG3_PATH = FIG_DIR / "03_bertrand_kaani_temporal_evolution.png"
FIG4_PATH = FIG_DIR / "04_bertrand_kaani_statistical_verification.png"

DOCX_OUT = REPORT_DIR / "Twin_Cyclones_Bertrand_Kaani_Academic_Paper.docx"
PDF_OUT = REPORT_DIR / "Twin_Cyclones_Bertrand_Kaani_Academic_Paper.pdf"
DOCX_COMPAT = REPORT_DIR / "Twin_Cyclones_Bertrand_Kaani_Mini_Research_Report.docx"
PDF_COMPAT = REPORT_DIR / "Twin_Cyclones_Bertrand_Kaani_Mini_Research_Report.pdf"


# =============================================================================
# MANUSCRIPT CONTENT — STRICTLY STRUCTURED BY "THE FISH MODEL"
# =============================================================================

JOURNAL_HEADER_LEFT = "JOURNAL OF TROPICAL & SYNOPTIC METEOROLOGY  •  ORIGINAL RESEARCH ARTICLE"
JOURNAL_HEADER_RIGHT = "DECEMBER 2026  |  INDIAN OCEAN CASE STUDY"

PAPER_TITLE = (
    "Inter-Hemispheric Dynamical Coupling and Near-Equatorial Intensification of "
    "Twin Tropical Cyclones Bertrand and Kaani in the Indian Ocean (December 2026)"
)
PAPER_AUTHORS = "Atmospheric Dynamics & Satellite Meteorology Research Study"
PAPER_AFFIL = (
    "Multi-Sensor Synoptic Investigation Integrating EUMETSAT Meteosat-9 IODC (45.5°E) Geostationary "
    "Observations, NOAA NCEP GFS 0.25°, and ECMWF IFS 0.25° Operational Analyses"
)
PAPER_DATES = (
    "Observation Window: 7–10 December 2026 (Synoptic Benchmark: 9 December 2026, 12:00 UTC)  •  "
    "Study Domain: 40°E–100°E, 20°S–20°N (N = 38,801 Grid Nodes)"
)

# 1. ABSTRACT — 4 Explicit Fish-Model Components
ABSTRACT_PARTS = [
    (
        "Problem Statement:",
        "Simultaneous 'twin' tropical cyclones straddling the geographic Equator represent a fundamental "
        "dynamical paradox because planetary Coriolis vorticity vanishes at zero latitude (f = 2Ω sin φ → 0), "
        "while posing severe, under-anticipated hydrometeorological hazards to low-latitude Indian Ocean "
        "island nations and trans-oceanic maritime corridors.",
    ),
    (
        "Methodology:",
        "An 84-hour longitudinal and cross-sectional observational–numerical investigation (7–10 December 2026; "
        "n = 16 paired 12-hourly vortex fixes; N = 38,801 native 0.25° grid nodes upsampled via bicubic "
        "splines to 0.05° [~5.5 km]) was conducted by combining 15-minute EUMETSAT Meteosat-9 SEVIRI (45.5°E) "
        "imagery with NOAA NCEP GFS 0.25° and ECMWF IFS 0.25° operational analyses. Forcing exposures and "
        "vortex outcomes were evaluated using Welch two-sample regime tests, nonlinear cyclostrophic "
        "pressure–wind regression, and stratified multi-model spatial verification.",
    ),
    (
        "Summary of Findings:",
        "On 9 December 2026 at 12:00 UTC, Southern Hemisphere Intense Tropical Cyclone Bertrand (7.75°S, "
        "79.50°E; clockwise; >120 kt / 217–241 km/h; 907.8–932.3 hPa) and Northern Hemisphere Cyclonic Storm "
        "Kaani (1.50°N, 78.75°E; counter-clockwise; intensifying from 45 kt to 98.7 kt / 183 km/h at 973.0 hPa "
        "just 167 km north of the Equator) reached a minimum geodesic separation of 1,032 km. Within the "
        "2,000 km Equatorial Westerly Wind Burst corridor, zonal wind exposure (+3.88 ± 3.27 vs. −2.11 ± "
        "3.77 m s⁻¹, t = 71.7, p < 10⁻¹⁵) and column moisture (58.8 ± 4.7 vs. 40.5 ± 16.7 mm, t = 125.8, "
        "p < 10⁻¹⁵) significantly exceeded ambient tropical background levels. Kaani operated in a strongly "
        "nonlinear cyclostrophic regime (|ζ850 / f| = 251–535), and storm intensities obeyed a unified "
        "cyclostrophic √ΔP scaling law (R² = 0.954, p = 8.70 × 10⁻¹¹). While GFS and ECMWF IFS exhibited high "
        "synoptic consistency (PWAT r = 0.988; outer-domain wind r = 0.891, RMSD = 4.00 km/h), un-bogused "
        "hydrostatic 0.25° IFS grids smoothed sub-grid inner eyewalls (core RMSD = 20.59 km/h).",
    ),
    (
        "Conclusion:",
        "Intense equatorial westerly momentum bursts and saturated moisture bridges can overcome vanishing "
        "planetary vorticity to sustain rapid cyclostrophic intensification within 1.5° of the Equator, "
        "underscoring the operational necessity of pairing 15-minute geostationary satellite surveillance "
        "with vortex-assimilating NWP guidance for vulnerable equatorial atoll nations.",
    ),
]

KEYWORDS = (
    "Twin tropical cyclones; Equatorial cyclogenesis; Cyclone Bertrand; Cyclone Kaani; EUMETSAT Meteosat-9 "
    "IODC; Cyclostrophic balance; Equatorial Westerly Wind Burst; Multi-model NWP verification."
)

# Numbered Display Equations
EQUATIONS = {
    1: ("f = 2Ω sin φ ≈ β y,    where  Ω = 7.2921 × 10⁻⁵ rad s⁻¹,   β = (2Ω cos φ) / a", "(1)"),
    2: ("ζ850 = η850 − f = (∂v / ∂x) − (∂u / ∂y)", "(2)"),
    3: ("Ro = Vmax / (|f| Rmax) >> 1,      Λ = |ζ850| / |f|", "(3)"),
    4: ("d_sep = 2 R_e arcsin( √[ sin²(Δφ/2) + cos(φ_B) cos(φ_K) sin²(Δλ/2) ] )", "(4)"),
    5: ("Vmax = β0 + β1 √(P_env − P_min),      RMSD = √[ (1/N) Σ (X_GFS − X_IFS)² ]", "(5)"),
}

# Academic Tables (Tables 1 to 4)
TABLE1_CAPTION = "Table 1. Observational Platform, Operational NWP Datasets, and Study Variable Definitions."
TABLE1_HEADERS = ["Data Source / Stratum", "Resolution & Sample Size", "Measured Variables", "Methodological Role (Fish Model)"]
TABLE1_ROWS = [
    [
        "EUMETSAT Meteosat-9\nSEVIRI (IODC, 45.5°E)",
        "1–3 km nadir; 15-min\n12 spectral channels",
        "Visible/true-color reflectance,\neyewall & CDO cloud morphology",
        "Observational cloud symmetry, pinhole\neye & equatorial cloud-bridge verification",
    ],
    [
        "NOAA NCEP GFS 0.25°\nOperational Analyses",
        "0.25° × 0.25° (~28 km)\nn = 8 cycles (7–10 Dec 2026)",
        "10 m U/V, surface gust, MSLET,\nPWAT, 850 hPa ABSV, 200 hPa U/V",
        "Primary longitudinal tracks (n = 16 fixes),\nvortex-relocated inner-core outcomes",
    ],
    [
        "ECMWF IFS 0.25°\nOperational Analysis",
        "0.25° × 0.25° (~28 km)\n9 Dec 2026, 12:00 UTC (0h)",
        "10u, 10v, MSLP, TCWV,\n850 hPa vo, 200 hPa div. (d200)",
        "Independent multi-model verification\n(N = 38,801 Indian Ocean grid nodes)",
    ],
    [
        "Stratified Spatial\nPopulation (09 Dec 12Z)",
        "0.05° refined (1,201 × 801)\nN_core = 634; N_wwb = 1,738",
        "Forcing exposures (u10, PWAT, D200)\nvs. vortex outcomes (Vmax, Pmin, ζ850)",
        "Welch two-sample exposure tests &\ncross-equatorial transect A–A' profiling",
    ],
]

TABLE2_CAPTION = (
    "Table 2. Longitudinal 12-Hourly Kinematic Track, Central Pressure, Peak 10 m Sustained Wind, and "
    "Inter-Centroid Geodesic Separation Derived from NOAA NCEP GFS 0.25° Analyses (7–10 December 2026; n = 16 Fixes)."
)
TABLE2_HEADERS = [
    "Synoptic Epoch\n(UTC)",
    "Bertrand Center\n(SH • CW)",
    "SH Pmin\n(hPa)",
    "Bertrand Vmax\n10 m Wind",
    "Kaani Center\n(NH • CCW)",
    "NH Pmin\n(hPa)",
    "Kaani Vmax\n10 m Wind",
    "Sep. d_sep\n(km)",
]
TABLE2_ROWS = [
    ["07 Dec 00Z", "4.75°S, 83.50°E", "944.0", "106.1 kt (196 km/h)", "5.50°N, 82.25°E", "1004.2", "26.7 kt (49 km/h)", "1,148"],
    ["07 Dec 12Z", "5.25°S, 83.75°E", "955.9", "85.9 kt (159 km/h)", "4.00°N, 82.00°E", "1004.8", "33.6 kt (62 km/h)", "1,047"],
    ["08 Dec 00Z", "6.00°S, 82.25°E", "944.2", "100.4 kt (186 km/h)", "4.00°N, 80.75°E", "1002.0", "28.4 kt (53 km/h)", "1,124"],
    ["08 Dec 12Z", "6.75°S, 81.00°E", "934.6", "109.8 kt (203 km/h)", "3.00°N, 80.25°E", "996.9", "36.3 kt (67 km/h)", "1,087"],
    ["09 Dec 00Z", "7.50°S, 80.50°E", "907.8", "130.3 kt (241 km/h)", "2.75°N, 79.50°E", "984.8", "57.9 kt (107 km/h)", "1,145"],
    ["09 Dec 12Z*", "7.75°S, 79.50°E", "932.3", "117.0 kt (217 km/h)", "1.50°N, 78.75°E", "983.3", "66.0 kt (122 km/h)", "1,032"],
    ["10 Dec 00Z", "8.25°S, 79.00°E", "950.0", "100.9 kt (187 km/h)", "1.50°N, 76.75°E", "973.3", "76.4 kt (141 km/h)", "1,112"],
    ["10 Dec 12Z", "8.50°S, 78.00°E", "967.0", "77.3 kt (143 km/h)", "2.00°N, 74.75°E", "973.0", "98.7 kt (183 km/h)", "1,222"],
]

TABLE3_CAPTION = (
    "Table 3. Dynamical Forcing Exposures and Vortex Response Outcomes at Peak Inter-Hemispheric Coupling "
    "(Wednesday 9 December 2026, 12:00 UTC)."
)
TABLE3_HEADERS = [
    "Dynamical Variable / Metric",
    "Intense Cyclone Bertrand (SH)",
    "Cyclonic Storm Kaani (NH)",
    "Dynamical & Statistical Significance",
]
TABLE3_ROWS = [
    [
        "Analyzed Center (GFS / ECMWF IFS)",
        "7.75°S, 79.50°E / 7.50°S, 79.50°E",
        "1.50°N, 78.75°E / 1.25°N, 78.50°E",
        "≤0.25° positional spread; d_sep = 1,032 km",
    ],
    [
        "Planetary Vorticity f = 2Ω sin φ",
        "−1.97 × 10⁻⁵ s⁻¹ (clockwise)",
        "+0.38 × 10⁻⁵ s⁻¹ (counter-clockwise)",
        "Kaani located 166.8 km from φ = 0° (f ≈ 0)",
    ],
    [
        "EUMETSAT / RSMC Bulletin Intensity",
        ">120 kt (>220 km/h), Category 4",
        "45 kt (83 km/h), gusts 55 kt (102 km/h)",
        "Mature SH major cyclone; incipient NH spin-up",
    ],
    [
        "NOAA GFS 0.25° Vmax / Surface Gust",
        "117.0 kt (216.6 km/h) / 227.5 km/h",
        "66.0 kt (122.2 km/h) / 128.5 km/h",
        "Assimilated inner eyewall matches advisory",
    ],
    [
        "ECMWF IFS 0.25° Grid-Resolved Vmax",
        "59.8 kt (110.7 km/h)",
        "30.3 kt (56.1 km/h)",
        "28 km hydrostatic smoothing of pinhole Rmax",
    ],
    [
        "Minimum MSLP (GFS / IFS)",
        "932.3 hPa (929.3 fine) / 978.0 hPa",
        "983.3 hPa / 1000.0 hPa",
        "81.2 hPa pressure deficit below ambient env.",
    ],
    [
        "850 hPa Relative Vorticity ζ850 (GFS / IFS)",
        "−491.4 / −175.1 (×10⁻⁵ s⁻¹)",
        "+204.2 / +95.8 (×10⁻⁵ s⁻¹)",
        "Sign-reversed inter-hemispheric vorticity dipole",
    ],
    [
        "Cyclostrophic Index Λ = |ζ850| / |f|",
        "88.9 (IFS) – 249.4 (GFS)",
        "250.8 (IFS) – 534.6 (GFS)",
        "Λ >> 1 (Ro >> 100): cyclostrophic dominance",
    ],
    [
        "Peak Column Moisture PWAT / TCWV",
        "77.0 mm (GFS) / 75.8 mm (IFS)",
        "77.5 mm (GFS) / 74.0 mm (IFS)",
        "WWB corridor: 58.8 ± 4.7 vs. 40.5 ± 16.7 mm*",
    ],
    [
        "200 hPa Outflow Divergence D200 (IFS)",
        "+43.2 × 10⁻⁵ s⁻¹",
        "+31.8 × 10⁻⁵ s⁻¹",
        "Dual upper-tropospheric mass evacuation",
    ],
]

TABLE4_CAPTION = (
    "Table 4. Stratified Statistical Verification Between NOAA NCEP GFS 0.25° and ECMWF IFS 0.25° Operational "
    "Analyses Across the Indian Ocean Study Domain (40°E–100°E, 20°S–20°N; 9 December 2026, 12:00 UTC)."
)
TABLE4_HEADERS = [
    "Evaluated Atmospheric Field",
    "Spatial Stratum (Sample N)",
    "Pearson r",
    "Mean Bias (GFS − IFS)",
    "RMSD",
    "GFS / IFS Peak",
]
TABLE4_ROWS = [
    ["Column Moisture (PWAT vs. TCWV)", "Full Domain (N = 38,801)", "0.988***", "−1.15 mm", "2.85 mm", "77.5 / 75.8 mm"],
    ["10 m Zonal Wind Component (u10)", "Full Domain (N = 38,801)", "0.938***", "+0.26 km/h", "5.32 km/h", "163.6 / 102.9 km/h"],
    ["10 m Sustained Wind Speed (W10)", "Full Domain (N = 38,801)", "0.892***", "+1.05 km/h", "4.76 km/h", "216.6 / 110.7 km/h"],
    ["10 m Sustained Wind Speed (W10)", "Outer Synoptic >2.5° (N = 38,167)", "0.891***", "+0.91 km/h", "4.00 km/h", "78.4 / 73.1 km/h"],
    ["10 m Sustained Wind Speed (W10)", "Inner Vortex ≤2.5° (N = 634)", "0.742***", "+9.24 km/h", "20.59 km/h", "216.6 / 110.7 km/h"],
    ["Mean Sea Level Pressure (MSLP)", "Full Domain (N = 38,801)", "0.802***", "−0.41 hPa", "1.32 hPa", "932.3 / 978.0 hPa (min)"],
    ["850 hPa Relative Vorticity (ζ850)", "Full Domain (N = 38,801)", "0.574***", "+0.01 ×10⁻⁵ s⁻¹", "5.38 ×10⁻⁵ s⁻¹", "−491.4 / −175.1 ×10⁻⁵"],
]

FIG1_CAPTION = (
    "Figure 1. Bicubic-refined (0.05°) 10 m sustained wind speed (dual km/h and knots scale), speed-weighted "
    "surface streamlines, Mean Sea Level Pressure isobars (hPa), and 12-hourly operational storm tracks "
    "(7–10 December 2026) for Twin Tropical Cyclones Bertrand (SH, clockwise) and Kaani (NH, counter-clockwise), "
    "valid Wednesday 9 December 2026 at 12:00 UTC. The cyan diamond at (0°, 45.5°E) denotes the EUMETSAT "
    "Meteosat-9 IODC geostationary sub-satellite point."
)
FIG2_CAPTION = (
    "Figure 2. Multi-layer synoptic and dynamical diagnostic suite valid 9 December 2026 at 12:00 UTC: "
    "(a) EUMETSAT Meteosat-9 SEVIRI visible/true-color view (45.5°E) resolving Bertrand's pinhole eye and Kaani's "
    "counter-clockwise spiral bands; (b) 850 hPa relative vorticity dipole (ζ850, 10⁻⁵ s⁻¹) and low-level flow "
    "vectors across φ = 0°; (c) Total Precipitable Water (mm), Equatorial Westerly Wind Burst isotachs "
    "(u10 = 8, 12, 16 m s⁻¹), and 200 hPa outflow vectors; and (d) cross-equatorial meridional transect A–A' "
    "(16°S → 10°N) comparing NOAA GFS 0.25° and ECMWF IFS 0.25° wind and MSLP profiles."
)
FIG3_CAPTION = (
    "Figure 3. Longitudinal 84-hour evolution across 12-hourly NOAA NCEP GFS 0.25° operational analyses "
    "(7 December 00Z to 10 December 12Z; n = 16 fixes): (a) maximum 10 m sustained wind speed (km/h) and minimum "
    "central MSLP (hPa); and (b) storm-center latitude straddling the Equator alongside inter-centroid geodesic "
    "separation distance d_sep (km), reaching a minimum of 1,032 km on 9 December 2026 at 12:00 UTC."
)
FIG4_CAPTION = (
    "Figure 4. Statistical scaling and multi-model verification diagnostics: (a) empirical and theoretical "
    "cyclostrophic √ΔP pressure–wind regression (R² = 0.954, p = 8.70 × 10⁻¹¹, shaded 95% confidence band) "
    "versus linear OLS regression (R² = 0.921) across all n = 16 storm fixes; and (b) stratified grid-point "
    "verification of 10 m wind speed between NOAA NCEP GFS 0.25° and ECMWF IFS 0.25° (N = 38,801 nodes), "
    "contrasting outer synoptic agreement (RMSD = 4.00 km/h) against sub-grid inner-core divergence (RMSD = 20.59 km/h)."
)

# Full IMRaD / Fish-Model Body Sections
MANUSCRIPT_SECTIONS = [
    # -------------------------------------------------------------------------
    # SECTION 1: INTRODUCTION (Fish Model: Lit review, Problem/burden, Known vs Unknown, Aim & Hypothesis)
    # -------------------------------------------------------------------------
    {
        "heading": "1. Introduction",
        "subsections": [
            {
                "subheading": "1.1 Literature Review and Theoretical Background",
                "paragraphs": [
                    "Tropical cyclogenesis is governed by six classical seasonal and synoptic prerequisites: warm upper-ocean thermal energy, conditional convective instability, high mid-tropospheric relative humidity, weak vertical wind shear, pre-existing low-level cyclonic disturbances, and non-zero planetary vorticity to organize radial inflow into tangential rotation (Gray, 1968; Holland, 1980). Because the vertical component of Earth's planetary rotation vanishes identically along the geographic Equator, fewer than 1.5% of global tropical cyclones achieve tropical-storm intensity equatorward of 5° latitude (Lander, 1990). Analytical equatorial beta-plane theory pioneered by Gill (1980) and extended to nonlinear barotropic breakdown by Ferreira and Schubert (1997) established that localized equatorial latent heating—typically embedded within the active convective envelope of the Madden–Julian Oscillation (MJO) or convectively coupled Equatorial Rossby (ER) waves (Kiladis et al., 2009)—excites a pair of symmetric off-equatorial cyclonic Rossby gyres straddling φ = 0°.",
                    "Observational case studies in the western North/South Pacific and eastern Indian Ocean demonstrate that when an impulsive Equatorial Westerly Wind Burst (WWB) develops between these gyres, strong meridional shear of the low-level zonal flow concentrates positive relative vorticity north of the Equator (counter-clockwise spin) and negative relative vorticity south of the Equator (clockwise spin), occasionally triggering simultaneous 'twin' tropical cyclones (Schreck & Molinari, 2009). In extreme instances—most notably Typhoon Vamei at 1.4°N in December 2001 (Chang et al., 2003) and Cyclone Agni at 0.7°N in November 2004—persistent cross-equatorial background shear allowed compact vortices to bypass the traditional 5° Coriolis barrier.",
                ],
            },
            {
                "subheading": "1.2 Problem Statement and Societal Hazard Burden",
                "paragraphs": [
                    "Despite advances in equatorial wave theory, simultaneous inter-hemispheric twin cyclones intensifying in close proximity (<1,200 km apart) across the central equatorial Indian Ocean remain exceptionally rare and operationally challenging. From a societal and disaster-management standpoint, near-equatorial cyclogenesis imposes a disproportionate hazard burden on low-lying equatorial island nations—particularly the Maldives archipelago (0.7°S–7.1°N), southern Sri Lanka, and East African coastal communities—where historical cyclone return periods are extremely long, coastal elevations frequently lie below 2 m above mean sea level, and built infrastructure is rarely engineered for hurricane-force winds or storm surges (Webster et al., 2005).",
                    "Accurate early warning across this data-sparse oceanic basin relies critically on continuous geostationary satellite surveillance from EUMETSAT's Meteosat-9 Indian Ocean Data Coverage (IODC) mission at 45.5°E (35,786 km altitude), which provides 15-minute multi-spectral imagery alongside COSPAS-SARSAT Search and Rescue distress relay and Indian Ocean Tsunami Warning System communications (EUMETSAT, 2026). Furthermore, qualitative public weather graphics frequently suffer from wind-scale saturation (e.g., truncating colorbars at 150 km/h during >220 km/h Category-4 events) or positional distortion, motivating rigorous, reproducible quantitative synoptic diagnostics.",
                ],
            },
            {
                "subheading": "1.3 Synthesis of Known Mechanisms Versus Knowledge Gaps",
                "paragraphs": [
                    "While existing literature thoroughly documents how planetary-scale MJO/ER wave envelopes initiate broad twin-gyre precursors (Gill, 1980; Kiladis et al., 2009), two critical scientific and operational gaps remain inadequately quantified for asymmetric, closely spaced Indian Ocean twin cyclones such as the December 2026 Bertrand–Kaani outbreak. First, it remains unclear how an incipient vortex diving equatorward to 1.50°N (Cyclone Kaani) resists destructive upper-level outflow shear from an adjacent Category-4 major cyclone (Intense Cyclone Bertrand at 7.75°S) separated by barely ~1,000 km. Second, the quantitative fidelity of operational 0.25° (~28 km) global numerical weather prediction (NWP) models—specifically comparing vortex-relocated NOAA NCEP GFS analyses against un-bogused hydrostatic ECMWF IFS analyses—has not been systematically stratified between outer synoptic forcing fields and sub-grid near-equatorial eyewalls.",
                ],
            },
            {
                "subheading": "1.4 Study Aim and Testable Hypotheses",
                "paragraphs": [
                    "The aim of this study is to quantify the synoptic structure, inter-hemispheric dynamical forcing mechanisms, cyclostrophic scaling, and multi-model NWP representation of Twin Tropical Cyclones Bertrand and Kaani over the Indian Ocean during 7–10 December 2026. Specifically, we test three falsifiable hypotheses: (H1) Atmospheric forcing exposures—low-level westerly momentum (u10) and column water vapor (PWAT)—within the inter-vortex equatorial corridor significantly exceed ambient tropical Indian Ocean background distributions; (H2) At 1.50°N, Kaani operates in a high-Rossby-number cyclostrophic regime (|ζ850 / f| >> 100) such that both hemispheres' storms conform to a single nonlinear √ΔP pressure–wind scaling law; and (H3) Operational 0.25° GFS and ECMWF IFS analyses achieve strong spatial agreement (r > 0.85) across outer synoptic fields while diverging sharply (RMSD > 15 km/h) inside sub-grid inner vortex cores.",
                ],
            },
        ],
    },
    # -------------------------------------------------------------------------
    # SECTION 2: METHODOLOGY (Fish Model: Study design, Population, Data source, Exposures/Outcomes, Stats)
    # -------------------------------------------------------------------------
    {
        "heading": "2. Methodology",
        "subsections": [
            {
                "subheading": "2.1 Study Design",
                "paragraphs": [
                    "We employed a quantitative, multi-sensor observational and numerical case-study design combining longitudinal 12-hourly storm-track analysis over an 84-hour window (7 December 2026, 00:00 UTC to 10 December 2026, 12:00 UTC) with high-resolution cross-sectional spatial diagnostics anchored at Wednesday 9 December 2026, 12:00 UTC—the primary EUMETSAT Meteosat-9 showcase epoch marking closest inter-hemispheric approach.",
                ],
            },
            {
                "subheading": "2.2 Study Domain and Stratified Atmospheric Sample Population",
                "paragraphs": [
                    "The spatial study domain encompasses the tropical Indian Ocean from 40°E to 100°E and 20°S to 20°N (surface area ≈ 2.95 × 10⁷ km²; buffered across 35°E–105°E, 25°S–25°N during boundary interpolation). On the native 0.25° × 0.25° global NWP lattice, the study population comprises N = 38,801 grid nodes (241 longitudes × 161 latitudes). To isolate vortex-scale processes from environmental forcing without spatial contamination, the domain population at 9 December 12:00 UTC was partitioned into three mutually exclusive strata: (i) the Inner Vortex Core Sub-Population (N_core = 634 nodes within radial Euclidean distance r ≤ 2.5° of either Bertrand's or Kaani's center); (ii) the Equatorial Westerly Wind Burst (WWB) Exposure Corridor (N_wwb = 1,738 non-core nodes spanning |φ| ≤ 2.5°, 62°E–84°E); and (iii) the Ambient Tropical Background Population (N_amb = 36,429 remaining nodes). Longitudinally, the vortex population consists of n = 16 paired storm-epoch observations (8 fixes each for Bertrand and Kaani at Δt = 12 h intervals).",
                ],
            },
            {
                "subheading": "2.3 Data Sources and Spatial Processing",
                "paragraphs": [
                    "Three authoritative operational datasets were integrated (Table 1): (1) EUMETSAT Meteosat-9 SEVIRI full-disk visible/true-color imagery acquired from 45.5°E on 9 December 2026; (2) NOAA NCEP Global Forecast System (GFS 0.25°) operational 0-hour GRIB2 atmospheric analyses extracted via HTTP byte-range indexing from the NOAA Big Data Project archive; and (3) ECMWF Integrated Forecasting System (IFS 0.25°) operational 0-hour open-data GRIB2 analysis valid 9 December 2026 at 12:00 UTC. For cartographic visualization and cross-equatorial profiling, native 0.25° (~28 km) fields were upsampled onto a continuous 0.05° × 0.05° (~5.5 km; 1,201 × 801 nodes) regular grid using piecewise bicubic spline interpolation overlaid on 10m-resolution Natural Earth coastlines.",
                ],
                "after_table": 1,
            },
            {
                "subheading": "2.4 Forcing Exposures, Response Outcomes, and Physical Equations",
                "paragraphs": [
                    "Following an exposure–outcome dynamical framework, environmental forcing variables (exposures) were defined as background planetary vorticity (f), 10 m equatorial zonal wind velocity (u10, m s⁻¹), column-integrated water vapor (PWAT / TCWV, kg m⁻² ≡ mm), and 200 hPa upper-tropospheric divergence (D200, s⁻¹). Storm response variables (outcomes) were defined as 10 m maximum sustained wind speed (Vmax, km/h and kt), 10 m peak surface gust, minimum central Mean Sea Level Pressure (Pmin, hPa), 850 hPa vertical relative vorticity (ζ850, s⁻¹), non-dimensional cyclostrophic dominance index (Λ), and inter-centroid geodesic separation (d_sep, km). Planetary Coriolis vorticity and its equatorial beta-plane gradient are given by:",
                ],
                "equation": 1,
                "post_eq_paragraphs": [
                    "where φ is geographic latitude and a = 6,371 km is Earth's mean radius. Vertical relative vorticity at 850 hPa was obtained by subtracting planetary vorticity from analyzed absolute vorticity (η850):",
                ],
                "equation2": 2,
                "post_eq2_paragraphs": [
                    "Dynamical departure from geostrophic balance was quantified via the local vortex Rossby number (Ro) and the non-dimensional relative-to-planetary vorticity ratio (Λ):",
                ],
                "equation3": 3,
                "post_eq3_paragraphs": [
                    "Great-circle geodesic separation d_sep between Bertrand (φ_B, λ_B) and Kaani (φ_K, λ_K) at each 12-hourly epoch was computed via the spherical Haversine relation:",
                ],
                "equation4": 4,
            },
            {
                "subheading": "2.5 Statistical and Multi-Model Verification Analysis",
                "paragraphs": [
                    "Continuous spatial exposures were summarized as mean ± standard deviation (SD) and compared between the Equatorial WWB Corridor (N_wwb = 1,738) and Ambient Background (N_amb = 36,429) using Welch's unequal-variance two-sample t-test (two-tailed α = 0.05). Across the n = 16 longitudinal vortex fixes, pressure–wind coupling was modeled using both Ordinary Least Squares (OLS) linear regression and theoretical cyclostrophic/gradient-wind square-root regression against ambient pressure deficit (ΔP = P_env − P_min, with P_env = 1,010.5 hPa), evaluated via Pearson r, Spearman rank ρ, coefficient of determination R², and 95% Student-t confidence bands. Inter-model consistency between NOAA GFS 0.25° and ECMWF IFS 0.25° across all N = 38,801 domain nodes and spatial strata was quantified using Pearson spatial correlation, Mean Bias (MB), and Root Mean Square Difference (RMSD):",
                ],
                "equation": 5,
            },
        ],
    },
    # -------------------------------------------------------------------------
    # SECTION 3: RESULTS (Fish Model: What did you find out, Primary & Secondary findings, Tables & Figures)
    # -------------------------------------------------------------------------
    {
        "heading": "3. Results",
        "subsections": [
            {
                "subheading": "3.1 Primary Finding I: Synoptic Architecture and 84-Hour Kinematic Coupling",
                "paragraphs": [
                    "At 12:00 UTC on Wednesday 9 December 2026, operational analyses resolved a highly organized pair of counter-rotating tropical cyclones quasi-meridionally aligned along ~79°E across the central Indian Ocean (Figure 1). In the Southern Hemisphere, Intense Tropical Cyclone Bertrand was centered at 7.75°S, 79.50°E in NOAA GFS (7.50°S, 79.50°E in ECMWF IFS), exhibiting clockwise cyclonic inflow, a minimum central pressure of 932.3 hPa (929.3 hPa on the 0.05° bicubic mesh), maximum 10 m sustained winds of 117.0 kt (216.6 km/h), and peak surface gusts of 227.5 km/h—consistent with EUMETSAT's >120 kt (>220 km/h) Category-4 bulletin. Simultaneously in the Northern Hemisphere, Cyclonic Storm Kaani was centered at 1.50°N, 78.75°E in GFS (1.25°N, 78.50°E in IFS)—just 166.8 km north of the Equator—exhibiting counter-clockwise circulation, a central pressure of 983.3 hPa, and assimilated core winds of 66.0 kt (122.2 km/h; gusts 128.5 km/h).",
                ],
                "after_figure": (FIG1_PATH, FIG1_CAPTION, 11.2),
                "post_fig_paragraphs": [
                    "Longitudinal tracking across 7–10 December 2026 (Table 2; Figure 3) reveals an inverse intensification phase coupled with progressive equatorial convergence. Between 7 December 00Z and 9 December 00Z, Bertrand tracked west-southwestward from 4.75°S to 7.50°S and deepened rapidly to an operational peak of 907.8 hPa (130.3 kt / 241 km/h), after which it gradually weakened to 967.0 hPa (77.3 kt) by 10 December 12Z. Conversely, Kaani migrated equatorward from 5.50°N on 7 December 00Z (26.7 kt, 1004.2 hPa) down to 1.50°N on 9 December 12Z–10 December 00Z; despite entering the vanishing-Coriolis zone (|φ| ≤ 2°), Kaani intensified continuously to 98.7 kt (183 km/h, 973.0 hPa) by 10 December 12Z while tracking westward to 74.75°E toward the Maldives. Geodesic separation d_sep oscillated between 1,032 km and 1,222 km (mean 1,114.6 ± 59.8 km), achieving its absolute minimum of 1,032 km precisely at 12:00 UTC on 9 December.",
                ],
                "after_table": 2,
                "after_figure2": (FIG3_PATH, FIG3_CAPTION, 8.2),
            },
            {
                "subheading": "3.2 Primary Finding II: Multi-Layer Dynamical Forcing and Exposure Contrasts",
                "paragraphs": [
                    "Multi-layer diagnostics (Figure 2; Table 3) quantify the physical exposures sustaining simultaneous twin intensification. In Meteosat-9 SEVIRI visible imagery (Figure 2a), Bertrand exhibits an axisymmetric central dense overcast pierced by a clear pinhole eye, linked across 0° to Kaani's tightly coiled counter-clockwise convective bands. At 850 hPa (Figure 2b), an anti-symmetric relative vorticity dipole straddles the Equator: ζ850 reaches −491.4 × 10⁻⁵ s⁻¹ in Bertrand (−175.1 × 10⁻⁵ s⁻¹ in IFS) and +204.2 × 10⁻⁵ s⁻¹ in Kaani (+95.8 × 10⁻⁵ s⁻¹ in IFS), separated by the ζ850 ≈ 0 equatorial shear line. Because planetary vorticity at 1.50°N is only f = +0.38 × 10⁻⁵ s⁻¹, Kaani's cyclostrophic dominance index reaches Λ = |ζ850 / f| = 250.8 (IFS) to 534.6 (GFS), confirming Hypothesis H2 that local rotational vorticity exceeded background planetary rotation by more than two orders of magnitude.",
                    "Hypothesis H1 is strongly supported by spatial regime tests across the Indian Ocean grid population. Within the non-core Equatorial WWB Exposure Corridor (N_wwb = 1,738), 10 m zonal wind averaged +3.88 ± 3.27 m s⁻¹ (peaking at 14.35 m s⁻¹ in IFS and 24.33 m s⁻¹ along the inner vortex periphery in GFS) compared with −2.11 ± 3.77 m s⁻¹ (easterly trades) across the Ambient Tropical Background (N_amb = 36,429; Welch t = 71.7, p < 10⁻¹⁵). Column moisture exposure was likewise highly enriched within the equatorial corridor (PWAT = 58.8 ± 4.7 mm vs. 40.5 ± 16.7 mm ambient; Welch t = 125.8, p < 10⁻¹⁵), reaching 77.0–77.5 mm inside the vortex cores (Figure 2c). Aloft, ECMWF IFS 200 hPa divergence peaked at +43.2 × 10⁻⁵ s⁻¹ over Bertrand and +31.8 × 10⁻⁵ s⁻¹ over Kaani, ventilating both updraft cores into separate poleward and equatorial outflow branches. Along meridional transect A–A' (Figure 2d), GFS resolves sharp M-shaped double-eyewall wind maxima (~200–217 km/h at 7.8°S and ~100–122 km/h at 1.5°N) flanking calm eyes (<15 km/h) and linked across φ = 0° by +50 to +60 km/h equatorial westerlies.",
                ],
                "after_figure": (FIG2_PATH, FIG2_CAPTION, 12.6),
                "after_table": 3,
            },
            {
                "subheading": "3.3 Secondary Findings: Cyclostrophic Pressure–Wind Law and Multi-Model Verification",
                "paragraphs": [
                    "Across all n = 16 longitudinal vortex fixes from both hemispheres, maximum sustained wind speed correlated strongly and negatively with minimum central pressure (linear Pearson r = −0.960, R² = 0.921, slope = −2.044 km h⁻¹ hPa⁻¹, p = 4.32 × 10⁻⁹; Spearman rank ρ = −0.979, p = 3.98 × 10⁻¹¹). Fitting the theoretical cyclostrophic square-root deficit model (Equation 5; Figure 4a) yielded superior explanatory power: Vmax (km/h) = −11.73 + 25.12 √(1010.5 − Pmin), achieving r = 0.977, R² = 0.954, and p = 8.70 × 10⁻¹¹, demonstrating that near-equatorial Kaani and Southern Hemisphere Bertrand followed an identical pressure–wind dynamical curve.",
                    "Stratified grid-point verification between NOAA GFS 0.25° and ECMWF IFS 0.25° across all N = 38,801 study nodes (Table 4; Figure 4b) confirms Hypothesis H3. Thermodynamic moisture fields were nearly identical across models (PWAT vs. TCWV: r = 0.988, MB = −1.15 mm, RMSD = 2.85 mm), and 10 m zonal wind showed robust basin-wide coherence (r = 0.938). For 10 m wind speed, the Outer Synoptic Domain (N_syn = 38,167; r > 2.5°) demonstrated tight agreement along the 1:1 line (r = 0.891, MB = +0.91 km/h, RMSD = 4.00 km/h). Inside the Inner Vortex Cores (N_core = 634; r ≤ 2.5°), however, RMSD increased more than fivefold to 20.59 km/h (MB = +9.24 km/h; peak 216.6 vs. 110.7 km/h), quantifying the under-representation of sub-grid pinhole eyewalls on un-bogused 28 km hydrostatic grids.",
                ],
                "after_figure": (FIG4_PATH, FIG4_CAPTION, 8.2),
                "after_table": 4,
            },
        ],
    },
    # -------------------------------------------------------------------------
    # SECTION 4: DISCUSSION (Fish Model: Interpretation vs existing knowledge, Significance, Implications, Limitations)
    # -------------------------------------------------------------------------
    {
        "heading": "4. Discussion",
        "subsections": [
            {
                "subheading": "4.1 Dynamical Interpretation and Contextualization Within Existing Literature",
                "paragraphs": [
                    "The empirical findings of this investigation refine and extend classical twin-cyclone theory into the extreme near-equatorial regime. Consistent with the idealized equatorial Rossby-wave response of Gill (1980) and observational composites by Schreck and Molinari (2009), the Bertrand–Kaani pair originated along the cyclonic meridional shear flanks of an intense, 2,000 km Equatorial Westerly Wind Burst (+3.88 m s⁻¹ mean zonal exposure vs. −2.11 m s⁻¹ ambient easterlies) embedded in a >75 mm PWAT moisture reservoir. What distinguishes the December 2026 event from typical western Pacific twin outbreaks—where daughter vortices generally form at 6°–10° latitude and migrate poleward—is Kaani's sustained equatorward contraction from 5.50°N to 1.50°N concurrent with rapid intensification from 36.3 kt to 98.7 kt.",
                    "Comparing Kaani with Typhoon Vamei (1.4°N in the confined South China Sea; Chang et al., 2003) reveals an analogous cyclostrophic survival mechanism operating over open Indian Ocean waters. Once horizontal barotropic shear (−∂u/∂y) across the northern edge of the Equatorial Westerly Wind Burst concentrated Kaani's 850 hPa relative vorticity above +10⁻³ s⁻¹ (Λ = |ζ850 / f| ≈ 251–535), radial pressure gradients were balanced almost entirely by centrifugal acceleration (V²/r) rather than Coriolis torque (fV). This explains why all n = 16 fixes from 1.50°N to 8.50°S collapsed onto a single √ΔP cyclostrophic curve explaining 95.4% of intensity variance (Figure 4a). Moreover, rather than disrupting Kaani via vertical wind shear, Bertrand's clockwise northern inflow reinforced the cross-equatorial westerly bridge feeding Kaani's southern semicircle while dual 200 hPa outflow maxima evacuated mass symmetrically away from the inner core.",
                ],
            },
            {
                "subheading": "4.2 Scientific Significance and Operational Forecasting Implications",
                "paragraphs": [
                    "Two major operational implications emerge for regional warning centers (RSMC New Delhi, RSMC La Réunion, and national meteorological services across the Maldives, Sri Lanka, and East Africa). First, equatorial proximity (|φ| < 2.5°) cannot be treated as a dynamical shield against severe cyclonic impacts when an active Equatorial Westerly Wind Burst and deep >70 mm PWAT plume are present; Kaani's westward progression along 1.5°N–2.0°N directed a rapidly intensifying cyclone straight toward the low-lying atolls of the Maldives. Second, our stratified GFS–ECMWF verification (Table 4; Figure 4b) demonstrates that while 0.25° global models provide highly reliable synoptic track and moisture guidance (PWAT r = 0.988), raw surface wind fields from un-bogused 28 km hydrostatic grids systematically smooth compact pinhole eyewalls (Rmax ~ 15–25 km) by up to 45–50%. Operational forecasters should therefore combine vortex-assimilating NWP guidance and ensemble products with 15-minute EUMETSAT Meteosat-9 IODC (45.5°E) geostationary imagery to diagnose rapid inner-core contraction in real time.",
                ],
            },
            {
                "subheading": "4.3 Study Strengths and Methodological Limitations",
                "paragraphs": [
                    "Key strengths of this work include the integration of real operational GRIB2 analyses from two flagship global NWP centers across N = 38,801 Indian Ocean nodes, objective hypothesis testing across stratified exposure regimes, and full reproducibility. Nevertheless, four limitations warrant consideration: (1) Horizontal grid resolution—even with 0.05° bicubic display refinement, the underlying 0.25° (~28 km) global analyses cannot explicitly resolve non-hydrostatic eyewall updrafts or mesovortices, which require 1–3 km cloud-resolving models; (2) Vortex bogusing dependence—because routine aircraft dropsonde reconnaissance is unavailable over the Indian Ocean, GFS inner-core wind and MSLP peaks rely partly on satellite-derived vortex relocation schemes; (3) Uncoupled upper-ocean thermodynamics—subsurface ocean mixed-layer heat content and wind-driven cold-wake upwelling were not explicitly modeled; and (4) Single-case scope—while statistically robust internally, pressure–wind regression coefficients derived from n = 16 fixes should be generalized cautiously across broader multi-decadal twin-cyclone climatologies.",
                ],
            },
        ],
    },
    # -------------------------------------------------------------------------
    # SECTION 5: CONCLUSION (Fish Model: The Take-Home Message)
    # -------------------------------------------------------------------------
    {
        "heading": "5. Conclusion",
        "subsections": [
            {
                "subheading": None,
                "paragraphs": [
                    "The December 2026 twin-cyclone outbreak of Intense Tropical Cyclone Bertrand (>120 kt, Southern Hemisphere) and Cyclonic Storm Kaani (intensifying past 66–99 kt at 1.50°N, Northern Hemisphere) demonstrates that vigorous equatorial westerly momentum bursts and saturated atmospheric moisture bridges (>75 mm PWAT) can overcome vanishing background Coriolis vorticity to sustain tightly coupled, mirror-symmetric tropical cyclones separated by barely 1,032 km across the Equator. Once spun up into a high-Rossby-number cyclostrophic regime (|ζ850 / f| > 250–530), low-latitude cyclones obey classical √ΔP pressure–wind scaling (R² = 0.954) and can intensify rapidly along perilous westward trajectories toward vulnerable equatorial island nations. Bridging the resolution gap between coarse hydrostatic NWP grids and sub-grid pinhole eyewalls requires sustained geostationary rapid-scan monitoring—exemplified by EUMETSAT's Meteosat-9 IODC service at 45.5°E—paired with vortex-resolving data assimilation to safeguard communities across the tropical Indian Ocean.",
                ],
            },
            {
                "subheading": "Data and Reproducibility Statement",
                "paragraphs": [
                    "All operational atmospheric datasets analyzed in this study are publicly accessible from the NOAA Big Data Project GFS 0.25° archive (https://noaa-gfs-bdp-pds.s3.amazonaws.com), the ECMWF IFS 0.25° Open Data repository (https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com), and EUMETSAT Meteosat-9 IODC services (https://www.eumetsat.int/msg-services). Python byte-range extraction, bicubic spatial refinement, and statistical verification scripts (ecCodes, Cartopy, SciPy, Matplotlib) are archived with the study repository.",
                ],
            },
        ],
    },
]

# 7. REFERENCES — Existing Knowledge Foundation (APA 7th / AMS Academic Format)
REFERENCES = [
    "Chang, C.-P., Liu, C.-H., & Kuo, H.-C. (2003). Typhoon Vamei: An equatorial tropical cyclone formation. Geophysical Research Letters, 30(3), 1150. https://doi.org/10.1029/2002GL016365",
    "ECMWF. (2026). Integrated Forecasting System (IFS) 0.25° operational open data archive (Cycle 2026-12-09 12:00 UTC). European Centre for Medium-Range Weather Forecasts.",
    "EUMETSAT. (2026). Image of the Week: Tropical cyclones Bertrand and Kaani, Meteosat-9 SEVIRI Indian Ocean Data Coverage (IODC, 45.5°E), Wednesday 9 December 2026. European Organisation for the Exploitation of Meteorological Satellites. https://www.eumetsat.int/msg-services",
    "Ferreira, R. N., & Schubert, W. H. (1997). Barotropic aspects of ITCZ breakdown. Journal of the Atmospheric Sciences, 54(2), 261–285.",
    "Gill, A. E. (1980). Some simple solutions for heat-induced tropical circulation. Quarterly Journal of the Royal Meteorological Society, 106(449), 447–462.",
    "Gray, W. M. (1968). Global view of the origin of tropical disturbances and storms. Monthly Weather Review, 96(10), 669–700.",
    "Holland, G. J. (1980). An analytic model of the wind and pressure profiles in hurricanes. Monthly Weather Review, 108(8), 1212–1218.",
    "Kiladis, G. N., Wheeler, M. C., Haertel, P. T., Straub, K. H., & Roundy, P. E. (2009). Convectively coupled equatorial waves. Reviews of Geophysics, 47(2), RG2003.",
    "Lander, M. A. (1990). Evolution of the cloud pattern of a tropical cyclone that formed near the equator. Monthly Weather Review, 118(5), 1194–1202.",
    "NOAA NCEP. (2026). Global Forecast System (GFS) 0.25° operational atmospheric analysis archive (2026-12-07 00:00 UTC to 2026-12-10 12:00 UTC). National Centers for Environmental Prediction.",
    "Schreck, C. J., & Molinari, J. (2009). A case study of an outbreak of twin tropical cyclones. Monthly Weather Review, 137(3), 863–875.",
    "Webster, P. J., Holland, G. J., Curry, J. A., & Chang, H.-R. (2005). Changes in tropical cyclone number, duration, and intensity in a warming environment. Science, 309(5742), 1844–1846.",
]

TABLES_REGISTRY = {
    1: (TABLE1_CAPTION, TABLE1_HEADERS, TABLE1_ROWS, [0.23, 0.21, 0.26, 0.30], [3.9, 3.6, 4.5, 5.2], None),
    2: (TABLE2_CAPTION, TABLE2_HEADERS, TABLE2_ROWS, [0.105, 0.145, 0.085, 0.175, 0.145, 0.085, 0.175, 0.085], [1.8, 2.45, 1.45, 2.95, 2.45, 1.45, 2.95, 1.5], 5),
    3: (TABLE3_CAPTION, TABLE3_HEADERS, TABLE3_ROWS, [0.27, 0.22, 0.22, 0.29], [4.6, 3.8, 3.8, 5.0], None),
    4: (TABLE4_CAPTION, TABLE4_HEADERS, TABLE4_ROWS, [0.24, 0.22, 0.10, 0.15, 0.12, 0.17], [4.1, 3.8, 1.7, 2.6, 2.0, 3.0], None),
}


# =============================================================================
# PART 1: PUBLICATION-GRADE MICROSOFT WORD (.DOCX) MANUSCRIPT
# =============================================================================

def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=100, right=100) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_booktabs_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="10" w:space="0" w:color="0F172A"/>'
        f'  <w:bottom w:val="single" w:sz="10" w:space="0" w:color="0F172A"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideV w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_word_field(run, field_name: str) -> None:
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_name))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.extend([fldChar1, instrText, fldChar2, fldChar3])


def add_docx_equation(doc: docx.Document, eq_id: int) -> None:
    expr, num_lbl = EQUATIONS[eq_id]
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    c0, c1 = tbl.rows[0].cells[0], tbl.rows[0].cells[1]
    c0.width = Cm(15.4)
    c1.width = Cm(1.8)
    set_cell_margins(c0, top=55, bottom=55, left=80, right=40)
    set_cell_margins(c1, top=55, bottom=55, left=20, right=60)
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(2)
    p0.paragraph_format.space_after = Pt(2)
    r0 = p0.add_run(expr)
    r0.italic = True
    r0.font.name = "Cambria"
    r0.font.size = Pt(10.0)
    r0.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(2)
    p1.paragraph_format.space_after = Pt(2)
    r1 = p1.add_run(num_lbl)
    r1.bold = True
    r1.font.name = "Georgia"
    r1.font.size = Pt(9.8)
    r1.font.color.rgb = RGBColor(0x33, 0x41, 0x55)


def add_docx_table_by_id(doc: docx.Document, tbl_id: int) -> None:
    caption, headers, rows, _, col_widths_cm, hl_idx = TABLES_REGISTRY[tbl_id]
    cap_p = doc.add_paragraph()
    cap_p.paragraph_format.space_before = Pt(9)
    cap_p.paragraph_format.space_after = Pt(3)
    cap_p.paragraph_format.keep_with_next = True
    idx_dot = caption.find(".", 5) + 1
    rc1 = cap_p.add_run(caption[:idx_dot] + " ")
    rc1.bold = True
    rc1.font.name = "Calibri"
    rc1.font.size = Pt(9.3)
    rc1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    rc2 = cap_p.add_run(caption[idx_dot:].strip())
    rc2.font.name = "Calibri"
    rc2.font.size = Pt(9.3)
    rc2.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_booktabs_borders(tbl)

    hdr_cells = tbl.rows[0].cells
    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    for j, h_txt in enumerate(headers):
        cell = hdr_cells[j]
        cell.width = Cm(col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "0F172A")
        set_cell_margins(cell, top=85, bottom=85, left=75, right=75)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(h_txt)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(8.1)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row_vals in enumerate(rows):
        row_cells = tbl.rows[i + 1].cells
        r_trPr = tbl.rows[i + 1]._tr.get_or_add_trPr()
        r_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        is_hl = hl_idx is not None and i == hl_idx
        bg = "FEF9C3" if is_hl else ("F8FAFC" if i % 2 == 1 else "FFFFFF")
        for j, val in enumerate(row_vals):
            cell = row_cells[j]
            cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=65, bottom=65, left=75, right=75)
            p = cell.paragraphs[0]
            left_col = (j == 0) or (len(headers) == 4 and j == 3)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if left_col else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.bold = is_hl or (j == 0 and len(headers) <= 4)
            run.font.name = "Calibri"
            run.font.size = Pt(8.0)
            run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    if tbl_id == 2:
        fn = doc.add_paragraph()
        fn.paragraph_format.space_before = Pt(2)
        fn.paragraph_format.space_after = Pt(7)
        rfn = fn.add_run("*09 Dec 12Z marks the primary EUMETSAT Meteosat-9 showcase epoch and minimum inter-centroid separation (1,032 km).")
        rfn.italic = True
        rfn.font.name = "Calibri"
        rfn.font.size = Pt(7.8)
        rfn.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    elif tbl_id == 4:
        fn = doc.add_paragraph()
        fn.paragraph_format.space_before = Pt(2)
        fn.paragraph_format.space_after = Pt(7)
        rfn = fn.add_run("***All spatial Pearson correlations significant at p < 0.0001 (two-tailed). RMSD = Root Mean Square Difference.")
        rfn.italic = True
        rfn.font.name = "Calibri"
        rfn.font.size = Pt(7.8)
        rfn.font.color.rgb = RGBColor(0x47, 0x55, 0x69)


def add_docx_figure(doc: docx.Document, img_path: Path, caption: str, width_cm: float = 16.8) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(9)
    idx_dot = caption.find(".", 6) + 1
    r1 = p_cap.add_run(caption[:idx_dot] + " ")
    r1.bold = True
    r1.font.name = "Calibri"
    r1.font.size = Pt(8.6)
    r1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    r2 = p_cap.add_run(caption[idx_dot:].strip())
    r2.italic = True
    r2.font.name = "Calibri"
    r2.font.size = Pt(8.6)
    r2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)


def build_word_manuscript() -> Path:
    doc = docx.Document()

    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(1.9)
        section.bottom_margin = Cm(1.9)
        section.left_margin = Cm(1.9)
        section.right_margin = Cm(1.9)
        section.different_first_page_header_footer = True

        hdr = section.header
        hp = hdr.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("Twin Tropical Cyclones Bertrand & Kaani (December 2026)  |  Original Research Article")
        hr.font.name = "Georgia"
        hr.font.size = Pt(8.0)
        hr.italic = True
        hr.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

        for ftr in (section.footer, section.first_page_footer):
            fp = ftr.paragraphs[0]
            fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            fr1 = fp.add_run("EUMETSAT Meteosat-9 IODC (45.5°E) • NOAA NCEP GFS 0.25° • ECMWF IFS 0.25°    |    Page ")
            fr1.font.name = "Calibri"
            fr1.font.size = Pt(8.0)
            fr1.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
            fr_pg = fp.add_run()
            fr_pg.font.name = "Calibri"
            fr_pg.font.size = Pt(8.0)
            fr_pg.bold = True
            add_word_field(fr_pg, "PAGE")
            fr_of = fp.add_run(" of ")
            fr_of.font.name = "Calibri"
            fr_of.font.size = Pt(8.0)
            fr_of.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
            fr_tot = fp.add_run()
            fr_tot.font.name = "Calibri"
            fr_tot.font.size = Pt(8.0)
            fr_tot.bold = True
            add_word_field(fr_tot, "NUMPAGES")

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Georgia"
    normal_style.font.size = Pt(10.0)
    normal_style.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    # Classic Academic Journal Masthead Strip
    mast_p = doc.add_paragraph()
    mast_p.paragraph_format.space_before = Pt(0)
    mast_p.paragraph_format.space_after = Pt(6)
    mast_pPr = mast_p._p.get_or_add_pPr()
    mast_pPr.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="14" w:space="4" w:color="0F172A"/>'
            f'  <w:bottom w:val="single" w:sz="6" w:space="4" w:color="0F172A"/>'
            f"</w:pBdr>"
        )
    )
    rm1 = mast_p.add_run(f"{JOURNAL_HEADER_LEFT}    •    {JOURNAL_HEADER_RIGHT}")
    rm1.bold = True
    rm1.font.name = "Calibri"
    rm1.font.size = Pt(8.2)
    rm1.font.color.rgb = RGBColor(0x03, 0x69, 0xA1)

    # Manuscript Title, Authors & Affiliations
    tp = doc.add_paragraph()
    tp.paragraph_format.space_before = Pt(4)
    tp.paragraph_format.space_after = Pt(6)
    tp.paragraph_format.line_spacing = 1.15
    rt = tp.add_run(PAPER_TITLE)
    rt.bold = True
    rt.font.name = "Georgia"
    rt.font.size = Pt(15.5)
    rt.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    au_p = doc.add_paragraph()
    au_p.paragraph_format.space_before = Pt(0)
    au_p.paragraph_format.space_after = Pt(2)
    rau = au_p.add_run(PAPER_AUTHORS)
    rau.bold = True
    rau.font.name = "Calibri"
    rau.font.size = Pt(10.2)
    rau.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    af_p = doc.add_paragraph()
    af_p.paragraph_format.space_before = Pt(0)
    af_p.paragraph_format.space_after = Pt(2)
    raf = af_p.add_run(PAPER_AFFIL)
    raf.italic = True
    raf.font.name = "Georgia"
    raf.font.size = Pt(8.8)
    raf.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    dt_p = doc.add_paragraph()
    dt_p.paragraph_format.space_before = Pt(0)
    dt_p.paragraph_format.space_after = Pt(8)
    rdt = dt_p.add_run(PAPER_DATES)
    rdt.font.name = "Calibri"
    rdt.font.size = Pt(8.3)
    rdt.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    # Structured Fish-Model Abstract Box
    abs_tbl = doc.add_table(rows=1, cols=1)
    abs_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    ac = abs_tbl.rows[0].cells[0]
    ac.width = Cm(17.2)
    set_cell_shading(ac, "F8FAFC")
    set_cell_margins(ac, top=130, bottom=130, left=160, right=160)
    ac._tc.get_or_add_tcPr().append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="10" w:space="0" w:color="0F172A"/>'
            f'  <w:bottom w:val="single" w:sz="10" w:space="0" w:color="0F172A"/>'
            f'  <w:left w:val="single" w:sz="20" w:space="0" w:color="0369A1"/>'
            f'  <w:right w:val="none"/>'
            f"</w:tcBorders>"
        )
    )
    ap_h = ac.paragraphs[0]
    ap_h.paragraph_format.space_after = Pt(4)
    rah = ap_h.add_run("ABSTRACT")
    rah.bold = True
    rah.font.name = "Calibri"
    rah.font.size = Pt(9.8)
    rah.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    for lbl, txt in ABSTRACT_PARTS:
        ap = ac.add_paragraph()
        ap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        ap.paragraph_format.space_before = Pt(0)
        ap.paragraph_format.space_after = Pt(3.5)
        ap.paragraph_format.line_spacing = 1.13
        rl = ap.add_run(lbl + " ")
        rl.bold = True
        rl.font.name = "Calibri"
        rl.font.size = Pt(9.0)
        rl.font.color.rgb = RGBColor(0x03, 0x69, 0xA1)
        rt_a = ap.add_run(txt)
        rt_a.font.name = "Georgia"
        rt_a.font.size = Pt(8.9)
        rt_a.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    ap_kw = ac.add_paragraph()
    ap_kw.paragraph_format.space_before = Pt(3)
    ap_kw.paragraph_format.space_after = Pt(0)
    rkw1 = ap_kw.add_run("Keywords: ")
    rkw1.bold = True
    rkw1.font.name = "Calibri"
    rkw1.font.size = Pt(8.6)
    rkw1.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    rkw2 = ap_kw.add_run(KEYWORDS)
    rkw2.italic = True
    rkw2.font.name = "Georgia"
    rkw2.font.size = Pt(8.6)
    rkw2.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    def add_h1(txt: str) -> None:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(13)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        p._p.get_or_add_pPr().append(
            parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="2" w:color="0369A1"/></w:pBdr>')
        )
        r = p.add_run(txt)
        r.bold = True
        r.font.name = "Georgia"
        r.font.size = Pt(12.2)
        r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    def add_h2(txt: str) -> None:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(txt)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(10.3)
        r.font.color.rgb = RGBColor(0x03, 0x69, 0xA1)

    def add_p(txt: str) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4.5)
        p.paragraph_format.line_spacing = 1.18
        r = p.add_run(txt)
        r.font.name = "Georgia"
        r.font.size = Pt(9.8)
        r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    for sec in MANUSCRIPT_SECTIONS:
        add_h1(sec["heading"])
        for sub in sec["subsections"]:
            if sub.get("subheading"):
                add_h2(sub["subheading"])
            for para in sub["paragraphs"]:
                add_p(para)
            if "equation" in sub:
                add_docx_equation(doc, sub["equation"])
            for para in sub.get("post_eq_paragraphs", []):
                add_p(para)
            if "equation2" in sub:
                add_docx_equation(doc, sub["equation2"])
            for para in sub.get("post_eq2_paragraphs", []):
                add_p(para)
            if "equation3" in sub:
                add_docx_equation(doc, sub["equation3"])
            for para in sub.get("post_eq3_paragraphs", []):
                add_p(para)
            if "equation4" in sub:
                add_docx_equation(doc, sub["equation4"])
            if "after_figure" in sub:
                fpath, fcap, _ = sub["after_figure"]
                add_docx_figure(doc, fpath, fcap, width_cm=16.8)
            for para in sub.get("post_fig_paragraphs", []):
                add_p(para)
            if "after_table" in sub:
                add_docx_table_by_id(doc, sub["after_table"])
            if "after_figure2" in sub:
                fpath2, fcap2, _ = sub["after_figure2"]
                add_docx_figure(doc, fpath2, fcap2, width_cm=16.8)

    add_h1("References")
    for ref in REFERENCES:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.75)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3.5)
        p.paragraph_format.line_spacing = 1.13
        r = p.add_run(ref)
        r.font.name = "Georgia"
        r.font.size = Pt(8.9)
        r.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    doc.save(DOCX_OUT)
    shutil.copy2(DOCX_OUT, DOCX_COMPAT)
    print(f"Saved Academic Word Manuscript -> {DOCX_OUT} ({DOCX_OUT.stat().st_size / 1024:.1f} KB)")
    return DOCX_OUT


# =============================================================================
# PART 2: PUBLICATION-GRADE JOURNAL PDF (.PDF) WITH SERIF + SANS TYPOGRAPHY
# =============================================================================

def register_journal_fonts() -> None:
    ttf_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    # Serif family for authentic academic journal prose
    pdfmetrics.registerFont(TTFont("DVSerif", str(ttf_dir / "DejaVuSerif.ttf")))
    pdfmetrics.registerFont(TTFont("DVSerif-Bold", str(ttf_dir / "DejaVuSerif-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DVSerif-Italic", str(ttf_dir / "DejaVuSerif-Italic.ttf")))
    pdfmetrics.registerFont(TTFont("DVSerif-BoldItalic", str(ttf_dir / "DejaVuSerif-BoldItalic.ttf")))
    pdfmetrics.registerFontFamily(
        "DVSerif",
        normal="DVSerif",
        bold="DVSerif-Bold",
        italic="DVSerif-Italic",
        boldItalic="DVSerif-BoldItalic",
    )
    # Sans family for crisp table headers, figure captions, and masthead metadata
    pdfmetrics.registerFont(TTFont("DVSans", str(ttf_dir / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DVSans-Bold", str(ttf_dir / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DVSans-Italic", str(ttf_dir / "DejaVuSans-Oblique.ttf")))
    pdfmetrics.registerFont(TTFont("DVSans-BoldItalic", str(ttf_dir / "DejaVuSans-BoldOblique.ttf")))
    pdfmetrics.registerFontFamily(
        "DVSans",
        normal="DVSans",
        bold="DVSans-Bold",
        italic="DVSans-Italic",
        boldItalic="DVSans-BoldItalic",
    )


class JournalNumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_running_furniture(num_pages)
            super().showPage()
        super().save()

    def _draw_running_furniture(self, page_count: int) -> None:
        page_num = self._pageNumber
        w, h = A4
        margin = 1.75 * cm
        self.saveState()

        if page_num > 1:
            self.setStrokeColor(colors.HexColor("#94A3B8"))
            self.setLineWidth(0.55)
            self.line(margin, h - 1.32 * cm, w - margin, h - 1.32 * cm)
            self.setFont("DVSerif-Italic", 7.6)
            self.setFillColor(colors.HexColor("#475569"))
            self.drawString(margin, h - 1.12 * cm, "Inter-Hemispheric Coupling of Twin Tropical Cyclones Bertrand & Kaani (Dec 2026)")
            self.setFont("DVSans-Bold", 7.4)
            self.drawRightString(w - margin, h - 1.12 * cm, "ORIGINAL RESEARCH ARTICLE")

        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.55)
        self.line(margin, 1.32 * cm, w - margin, 1.32 * cm)
        self.setFont("DVSans", 7.4)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(margin, 0.92 * cm, "EUMETSAT Meteosat-9 IODC (45.5°E)  •  NOAA NCEP GFS 0.25°  •  ECMWF IFS 0.25°")
        self.setFont("DVSans-Bold", 7.8)
        self.setFillColor(colors.HexColor("#1E293B"))
        self.drawRightString(w - margin, 0.92 * cm, f"Page {page_num} of {page_count}")
        self.restoreState()


def esc_xml(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rl_scaled_image(img_path: Path, max_w_cm: float, max_h_cm: float) -> RLImage:
    with PILImage.open(img_path) as im:
        px_w, px_h = im.size
    aspect = px_h / float(px_w)
    w_pt = max_w_cm * cm
    h_pt = w_pt * aspect
    if h_pt > max_h_cm * cm:
        h_pt = max_h_cm * cm
        w_pt = h_pt / aspect
    img = RLImage(str(img_path), width=w_pt, height=h_pt)
    img.hAlign = "CENTER"
    return img


def build_pdf_manuscript() -> Path:
    register_journal_fonts()
    page_w, page_h = A4
    margin = 1.75 * cm
    usable_w = page_w - 2 * margin

    doc = BaseDocTemplate(
        str(PDF_OUT),
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=1.65 * cm,
        bottomMargin=1.65 * cm,
        title=PAPER_TITLE,
        author=PAPER_AUTHORS,
    )
    frame_first = Frame(margin, 1.6 * cm, usable_w, page_h - 2.95 * cm, id="first")
    frame_later = Frame(margin, 1.6 * cm, usable_w, page_h - 3.25 * cm, id="later")
    doc.addPageTemplates(
        [
            PageTemplate(id="FirstPage", frames=[frame_first]),
            PageTemplate(id="LaterPages", frames=[frame_later]),
        ]
    )

    # Academic Journal Styles
    st_mast_l = ParagraphStyle("MastL", fontName="DVSans-Bold", fontSize=6.9, leading=9.0, textColor=colors.HexColor("#0369A1"))
    st_mast_r = ParagraphStyle("MastR", fontName="DVSans-Bold", fontSize=6.9, leading=9.0, alignment=TA_RIGHT, textColor=colors.HexColor("#475569"))
    st_title = ParagraphStyle("JTitle", fontName="DVSerif-Bold", fontSize=13.4, leading=17.4, textColor=colors.HexColor("#0F172A"), spaceBefore=5, spaceAfter=5)
    st_auth = ParagraphStyle("JAuth", fontName="DVSans-Bold", fontSize=9.1, leading=12.0, textColor=colors.HexColor("#1E293B"), spaceAfter=2)
    st_affil = ParagraphStyle("JAffil", fontName="DVSerif-Italic", fontSize=8.1, leading=11.0, textColor=colors.HexColor("#475569"), spaceAfter=2)
    st_dates = ParagraphStyle("JDates", fontName="DVSans", fontSize=7.5, leading=10.0, textColor=colors.HexColor("#64748B"), spaceAfter=7)

    st_abs_hdr = ParagraphStyle("AbsH", fontName="DVSans-Bold", fontSize=8.8, leading=11.2, textColor=colors.HexColor("#0F172A"), spaceAfter=3)
    st_abs_p = ParagraphStyle("AbsP", fontName="DVSerif", fontSize=8.1, leading=11.6, alignment=TA_JUSTIFY, textColor=colors.HexColor("#1E293B"), spaceAfter=3.2)
    st_kw = ParagraphStyle("KW", fontName="DVSerif-Italic", fontSize=7.9, leading=10.8, textColor=colors.HexColor("#334155"), spaceBefore=2)

    st_h1 = ParagraphStyle("JH1", fontName="DVSerif-Bold", fontSize=11.0, leading=14.0, textColor=colors.HexColor("#0F172A"), spaceBefore=10, spaceAfter=2.5, keepWithNext=True)
    st_h2 = ParagraphStyle("JH2", fontName="DVSans-Bold", fontSize=9.1, leading=12.0, textColor=colors.HexColor("#0369A1"), spaceBefore=6.5, spaceAfter=2.2, keepWithNext=True)
    st_body = ParagraphStyle("JBody", fontName="DVSerif", fontSize=8.65, leading=12.8, alignment=TA_JUSTIFY, textColor=colors.HexColor("#1E293B"), spaceAfter=4.2)

    st_eq = ParagraphStyle("JEq", fontName="DVSerif-Italic", fontSize=8.7, leading=12.0, alignment=TA_CENTER, textColor=colors.HexColor("#0F172A"))
    st_eqn = ParagraphStyle("JEqN", fontName="DVSerif-Bold", fontSize=8.6, leading=12.0, alignment=TA_RIGHT, textColor=colors.HexColor("#334155"))

    st_fig_cap = ParagraphStyle("JFigCap", fontName="DVSans", fontSize=7.7, leading=10.8, alignment=TA_JUSTIFY, textColor=colors.HexColor("#334155"), spaceBefore=3, spaceAfter=7)
    st_tbl_cap = ParagraphStyle("JTblCap", fontName="DVSans", fontSize=7.9, leading=10.8, alignment=TA_JUSTIFY, textColor=colors.HexColor("#0F172A"), spaceBefore=6, spaceAfter=3, keepWithNext=True)
    st_tbl_fn = ParagraphStyle("JTblFn", fontName="DVSans-Italic", fontSize=7.1, leading=9.6, textColor=colors.HexColor("#475569"), spaceBefore=2, spaceAfter=6)

    st_th = ParagraphStyle("JTH", fontName="DVSans-Bold", fontSize=7.0, leading=9.0, alignment=TA_CENTER, textColor=colors.white)
    st_th_l = ParagraphStyle("JTHL", fontName="DVSans-Bold", fontSize=7.0, leading=9.0, alignment=TA_LEFT, textColor=colors.white)
    st_td = ParagraphStyle("JTD", fontName="DVSans", fontSize=6.95, leading=9.1, alignment=TA_CENTER, textColor=colors.HexColor("#0F172A"))
    st_td_l = ParagraphStyle("JTDL", fontName="DVSans", fontSize=6.95, leading=9.1, alignment=TA_LEFT, textColor=colors.HexColor("#0F172A"))
    st_td_b = ParagraphStyle("JTDB", fontName="DVSans-Bold", fontSize=6.95, leading=9.1, alignment=TA_CENTER, textColor=colors.HexColor("#0F172A"))
    st_td_bl = ParagraphStyle("JTDBL", fontName="DVSans-Bold", fontSize=6.95, leading=9.1, alignment=TA_LEFT, textColor=colors.HexColor("#0F172A"))

    st_ref = ParagraphStyle("JRef", fontName="DVSerif", fontSize=7.85, leading=11.0, leftIndent=16, firstLineIndent=-16, alignment=TA_JUSTIFY, textColor=colors.HexColor("#334155"), spaceAfter=3.2)

    story = [NextPageTemplate("LaterPages")]

    # Journal Masthead Bar (classic academic double rule)
    mast_tbl = Table(
        [[Paragraph(esc_xml(JOURNAL_HEADER_LEFT), st_mast_l), Paragraph(esc_xml(JOURNAL_HEADER_RIGHT), st_mast_r)]],
        colWidths=[usable_w * 0.65, usable_w * 0.35],
    )
    mast_tbl.setStyle(
        TableStyle(
            [
                ("LINEABOVE", (0, 0), (-1, 0), 1.5, colors.HexColor("#0F172A")),
                ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.HexColor("#0F172A")),
                ("TOPPADDING", (0, 0), (-1, 0), 4),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 4),
                ("LEFTPADDING", (0, 0), (-1, 0), 0),
                ("RIGHTPADDING", (0, 0), (-1, 0), 0),
            ]
        )
    )
    story.append(mast_tbl)
    story.append(Paragraph(esc_xml(PAPER_TITLE), st_title))
    story.append(Paragraph(esc_xml(PAPER_AUTHORS), st_auth))
    story.append(Paragraph(esc_xml(PAPER_AFFIL), st_affil))
    story.append(Paragraph(esc_xml(PAPER_DATES), st_dates))

    # Structured Fish-Model Abstract Box
    abs_flow = [Paragraph("ABSTRACT", st_abs_hdr)]
    for lbl, txt in ABSTRACT_PARTS:
        abs_flow.append(
            Paragraph(
                f'<font name="DVSans-Bold" color="#0369A1">{esc_xml(lbl)}</font> {esc_xml(txt)}',
                st_abs_p,
            )
        )
    abs_flow.append(Paragraph(f'<font name="DVSans-Bold" color="#0F172A">Keywords:</font> {esc_xml(KEYWORDS)}', st_kw))

    t_abs = Table([[abs_flow]], colWidths=[usable_w])
    t_abs.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("LINEABOVE", (0, 0), (-1, 0), 1.1, colors.HexColor("#0F172A")),
                ("LINEBELOW", (0, -1), (-1, -1), 1.1, colors.HexColor("#0F172A")),
                ("LINEBEFORE", (0, 0), (0, -1), 2.8, colors.HexColor("#0369A1")),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(t_abs)
    story.append(Spacer(1, 3))

    def rl_equation(eq_id: int):
        expr, num_lbl = EQUATIONS[eq_id]
        et = Table(
            [[Paragraph(esc_xml(expr), st_eq), Paragraph(esc_xml(num_lbl), st_eqn)]],
            colWidths=[usable_w * 0.90, usable_w * 0.10],
        )
        et.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                ]
            )
        )
        return et

    def rl_figure(img_path: Path, caption: str, max_h_cm: float):
        idx_dot = caption.find(".", 6) + 1
        cap_html = f'<font name="DVSans-Bold" color="#0F172A">{esc_xml(caption[:idx_dot])}</font> <i>{esc_xml(caption[idx_dot:].strip())}</i>'
        return KeepTogether(
            [
                Spacer(1, 3),
                rl_scaled_image(img_path, max_w_cm=usable_w / cm, max_h_cm=max_h_cm),
                Paragraph(cap_html, st_fig_cap),
            ]
        )

    def rl_table_by_id(tbl_id: int):
        caption, headers, rows, fracs, _, hl_idx = TABLES_REGISTRY[tbl_id]
        idx_dot = caption.find(".", 5) + 1
        cap_html = f'<font name="DVSans-Bold">{esc_xml(caption[:idx_dot])}</font> {esc_xml(caption[idx_dot:].strip())}'

        col_w = [usable_w * f for f in fracs]
        matrix = [
            [Paragraph(esc_xml(h).replace("\n", "<br/>"), st_th_l if j == 0 else st_th) for j, h in enumerate(headers)]
        ]
        for i, r in enumerate(rows):
            is_hl = hl_idx is not None and i == hl_idx
            r_cells = []
            for j, val in enumerate(r):
                left_c = (j == 0) or (len(headers) == 4 and j == 3)
                if is_hl or (j == 0 and len(headers) <= 4):
                    st_use = st_td_bl if left_c else st_td_b
                else:
                    st_use = st_td_l if left_c else st_td
                r_cells.append(Paragraph(esc_xml(val).replace("\n", "<br/>"), st_use))
            matrix.append(r_cells)

        tbl = Table(matrix, colWidths=col_w, repeatRows=1)
        cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, 0), 5.0),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 5.0),
            ("TOPPADDING", (0, 1), (-1, -1), 3.8),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 3.8),
            ("LEFTPADDING", (0, 0), (-1, -1), 4.0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4.0),
            ("LINEABOVE", (0, 0), (-1, 0), 1.1, colors.HexColor("#0F172A")),
            ("LINEBELOW", (0, -1), (-1, -1), 1.1, colors.HexColor("#0F172A")),
            ("LINEBELOW", (0, 0), (-1, -2), 0.35, colors.HexColor("#E2E8F0")),
        ]
        for i in range(len(rows)):
            bg = colors.HexColor("#FEF9C3") if (hl_idx is not None and i == hl_idx) else (colors.HexColor("#F8FAFC") if i % 2 == 1 else colors.white)
            cmds.append(("BACKGROUND", (0, i + 1), (-1, i + 1), bg))
        tbl.setStyle(TableStyle(cmds))

        elems = [Paragraph(cap_html, st_tbl_cap), tbl]
        if tbl_id == 2:
            elems.append(Paragraph("*09 Dec 12Z marks the primary EUMETSAT Meteosat-9 showcase epoch and minimum inter-centroid geodesic separation (1,032 km).", st_tbl_fn))
        elif tbl_id == 3:
            elems.append(Paragraph("*Equatorial WWB corridor (N = 1,738) vs. ambient tropical background (N = 36,429): Welch two-sample t = 125.8, p < 10⁻¹⁵.", st_tbl_fn))
        elif tbl_id == 4:
            elems.append(Paragraph("***All spatial Pearson correlations significant at p < 0.0001 (two-tailed). RMSD = Root Mean Square Difference.", st_tbl_fn))
        else:
            elems.append(Spacer(1, 5))
        return KeepTogether(elems)

    # Render Sections 1..5 preventing orphan headings
    for sec in MANUSCRIPT_SECTIONS:
        subs = sec["subsections"]
        first_sub = subs[0]

        head_group = [
            Paragraph(esc_xml(sec["heading"]), st_h1),
            HRFlowable(width="100%", thickness=0.9, color=colors.HexColor("#0369A1"), spaceBefore=0, spaceAfter=3.5),
        ]
        if first_sub.get("subheading"):
            head_group.append(Paragraph(esc_xml(first_sub["subheading"]), st_h2))
        head_group.append(Paragraph(esc_xml(first_sub["paragraphs"][0]), st_body))
        story.append(KeepTogether(head_group))

        for extra_p in first_sub["paragraphs"][1:]:
            story.append(Paragraph(esc_xml(extra_p), st_body))

        def emit_sub_extras(sub_dict: dict) -> None:
            if "equation" in sub_dict:
                story.append(rl_equation(sub_dict["equation"]))
            for para in sub_dict.get("post_eq_paragraphs", []):
                story.append(Paragraph(esc_xml(para), st_body))
            if "equation2" in sub_dict:
                story.append(rl_equation(sub_dict["equation2"]))
            for para in sub_dict.get("post_eq2_paragraphs", []):
                story.append(Paragraph(esc_xml(para), st_body))
            if "equation3" in sub_dict:
                story.append(rl_equation(sub_dict["equation3"]))
            for para in sub_dict.get("post_eq3_paragraphs", []):
                story.append(Paragraph(esc_xml(para), st_body))
            if "equation4" in sub_dict:
                story.append(rl_equation(sub_dict["equation4"]))
            if "after_figure" in sub_dict:
                fpath, fcap, max_h = sub_dict["after_figure"]
                story.append(rl_figure(fpath, fcap, max_h))
            for para in sub_dict.get("post_fig_paragraphs", []):
                story.append(Paragraph(esc_xml(para), st_body))
            if "after_table" in sub_dict:
                story.append(rl_table_by_id(sub_dict["after_table"]))
            if "after_figure2" in sub_dict:
                fpath2, fcap2, max_h2 = sub_dict["after_figure2"]
                story.append(rl_figure(fpath2, fcap2, max_h2))

        emit_sub_extras(first_sub)

        for sub in subs[1:]:
            if sub.get("subheading"):
                story.append(
                    KeepTogether(
                        [
                            Paragraph(esc_xml(sub["subheading"]), st_h2),
                            Paragraph(esc_xml(sub["paragraphs"][0]), st_body),
                        ]
                    )
                )
                for extra_p in sub["paragraphs"][1:]:
                    story.append(Paragraph(esc_xml(extra_p), st_body))
            else:
                for para in sub["paragraphs"]:
                    story.append(Paragraph(esc_xml(para), st_body))
            emit_sub_extras(sub)

    # References Section (keep heading with first 2 citations)
    story.append(
        KeepTogether(
            [
                Paragraph("References", st_h1),
                HRFlowable(width="100%", thickness=0.9, color=colors.HexColor("#0369A1"), spaceBefore=0, spaceAfter=3.5),
                Paragraph(esc_xml(REFERENCES[0]), st_ref),
                Paragraph(esc_xml(REFERENCES[1]), st_ref),
            ]
        )
    )
    for ref in REFERENCES[2:]:
        story.append(Paragraph(esc_xml(ref), st_ref))

    doc.build(story, canvasmaker=JournalNumberedCanvas)
    shutil.copy2(PDF_OUT, PDF_COMPAT)
    print(f"Saved Academic PDF Manuscript  -> {PDF_OUT} ({PDF_OUT.stat().st_size / 1024:.1f} KB)")
    return PDF_OUT


def main() -> None:
    build_word_manuscript()
    build_pdf_manuscript()


if __name__ == "__main__":
    main()
