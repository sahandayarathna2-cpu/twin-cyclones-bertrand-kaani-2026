# Inter-Hemispheric Dynamical Coupling of Equatorial Twin Tropical Cyclones Bertrand & Kaani (Indian Ocean, December 2026)

[![DOI: 10.5281/zenodo.25224957](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25224957-0284C7?logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25224957)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-0D9488?logo=creativecommons&logoColor=white)](https://creativecommons.org/licenses/by/4.0/)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Data: NOAA GFS & ECMWF IFS](https://img.shields.io/badge/NWP_Data-NOAA_GFS_0.25%C2%B0_%26_ECMWF_IFS_0.25%C2%B0-0284C7)
![Satellite: EUMETSAT Meteosat-9](https://img.shields.io/badge/Satellite-EUMETSAT_Meteosat--9_IODC_(45.5%C2%B0E)-0F172A)

High-resolution (`350 DPI`) Python synoptic, dynamical, and statistical research suite investigating the rare near-equatorial **Twin Tropical Cyclones Bertrand (Southern Hemisphere, clockwise)** and **Kaani (Northern Hemisphere, counter-clockwise)** over the Indian Ocean during **7–10 December 2026** (primary EUMETSAT Meteosat-9 showcase epoch: **Wednesday 9 December 2026, 12:00 UTC**).

- **Author:** **L.P.T.S. Dayarathna** — *Postgraduate Institute of Agriculture, University of Peradeniya, Sri Lanka*
- **Published Paper (Zenodo DOI):** [https://doi.org/10.5281/zenodo.25224957](https://doi.org/10.5281/zenodo.25224957)
- **Full Manuscript PDF (11 pages):** [`reports/Twin_Cyclones_Bertrand_Kaani_Academic_Paper.pdf`](reports/Twin_Cyclones_Bertrand_Kaani_Academic_Paper.pdf)

---

## Key Synoptic & Dynamical Findings

- **Closest Inter-Hemispheric Approach (`1,032 km`):** On **9 December 2026 at 12:00 UTC**, Category-4 **Intense Tropical Cyclone Bertrand** (`7.75°S, 79.50°E`; `932.3 hPa` [`907.8 hPa` peak at `00Z`]; sustained core winds `117–130 kt` / `217–241 km/h`) and intensifying **Cyclonic Storm Kaani** (`1.50°N, 78.75°E` — just **`166.8 km` north of the Equator**; strengthening to `98.7 kt` / `183 km/h` at `973.0 hPa` by `10 Dec 12Z`) achieved a minimum geodesic separation of `1,032 km`.
- **Equatorial Westerly Wind Burst & Moisture Bridge:** Across $N = 38,801$ stratified `0.25°` Indian Ocean grid nodes (`40°E–100°E, 20°S–20°N`), low-level zonal wind exposure ($+3.88 \pm 3.27$ vs. $-2.11 \pm 3.77\text{ m s}^{-1}$; Welch $t = 71.7, p < 10^{-15}$) and column water vapor ($58.8 \pm 4.7$ vs. $40.5 \pm 16.7\text{ mm}$; Welch $t = 125.8, p < 10^{-15}$, peaking at `77.5 mm`) were strongly elevated inside the `2,000 km` equatorial coupling corridor.
- **High-Rossby-Number Cyclostrophic Regime at `1.50°N`:** Kaani's `850 hPa` relative-to-planetary vorticity ratio reached $\Lambda = |\zeta_{850}/f| = 250.8\text{ (IFS)} \text{ to } 534.6\text{ (GFS)}$, and all $n = 16$ storm fixes across both hemispheres followed a unified cyclostrophic pressure–wind scaling law: $V_{\max}\ (\text{km h}^{-1}) = -11.73 + 25.12\sqrt{1010.5 - P_{\min}}$ ($R^2 = 0.954, r = 0.977, p = 8.70 \times 10^{-11}$).
- **Multi-Model NWP Verification (`GFS 0.25°` vs. `ECMWF IFS 0.25°`):** Both operational models achieved near-identical thermodynamic structure (`PWAT` $r = 0.988, \text{RMSD} = 2.85\text{ mm}$) and outer-domain wind coherence ($r = 0.891, \text{RMSD} = 4.00\text{ km h}^{-1}$), while un-bogused `28 km` hydrostatic grids smoothed sub-grid pinhole eyewalls (inner-core $\text{RMSD} = 20.59\text{ km h}^{-1}$).

---

## High-Resolution Figures (`350 DPI`)

### 1. Basin-Scale 10 m Sustained Wind Speed, Streamlines, MSLP & 4-Day Tracks
![Figure 1 — 10 m Wind Speed, Streamlines & MSLP](figures/01_bertrand_kaani_10m_wind_synoptic_analysis.png)

### 2. Multi-Layer Dynamical & Meteosat-9 SEVIRI Diagnostic Quad-Chart
![Figure 2 — Multi-Layer Dynamical Quad Analysis](figures/02_bertrand_kaani_dynamical_quad_analysis.png)

### 3. Longitudinal 84-Hour Intensity Trajectory & Equatorial Geodesic Separation
![Figure 3 — 4-Day Temporal Evolution & Geodesic Separation](figures/03_bertrand_kaani_temporal_evolution.png)

### 4. Cyclostrophic Pressure–Wind Regression & Stratified GFS–ECMWF Verification
![Figure 4 — Statistical Scaling & Multi-Model Verification](figures/04_bertrand_kaani_statistical_verification.png)

---

## Repository Structure

```text
twin-cyclones-analysis/
├── fetch_data.py                  # HTTP byte-range GRIB2 extractor (NOAA GFS 0.25° & ECMWF IFS 0.25°)
├── analyze_twin_cyclones.py       # Figures 1 & 2: High-res Cartopy synoptic & 4-panel dynamical suite
├── plot_figure_3_temporal.py      # Figure 3: 84-hour wind/MSLP evolution & geodesic separation
├── plot_figure_4_statistics.py    # Figure 4: Cyclostrophic regression & GFS vs. ECMWF verification
├── generate_research_reports.py   # Builds Fish-Model academic manuscript (.pdf and .docx)
├── requirements.txt               # Python scientific & document dependencies
├── data/
│   ├── indian_ocean_20261209_12z.npz   # Cached subsetted operational NWP fields & 4-day tracks
│   └── meteosat9_20261209.jpg          # EUMETSAT Meteosat-9 SEVIRI IODC (45.5°E) scene
├── figures/
│   ├── 01_bertrand_kaani_10m_wind_synoptic_analysis.png
│   ├── 02_bertrand_kaani_dynamical_quad_analysis.png
│   ├── 03_bertrand_kaani_temporal_evolution.png
│   └── 04_bertrand_kaani_statistical_verification.png
└── reports/
    └── Twin_Cyclones_Bertrand_Kaani_Academic_Paper.pdf
```

---

## Reproducing the Analysis

```bash
pip install -r requirements.txt

# 1. Fetch & cache operational NOAA GFS 0.25° & ECMWF IFS 0.25° GRIB2 slices
python fetch_data.py

# 2. Render all four 350 DPI figures
python analyze_twin_cyclones.py
python plot_figure_3_temporal.py
python plot_figure_4_statistics.py

# 3. Generate the publication-grade PDF and Word (.docx) manuscripts
python generate_research_reports.py
```

## How to Cite & License

Licensed under **Creative Commons Attribution 4.0 International ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/))** — © 2026 **L.P.T.S. Dayarathna** (*Postgraduate Institute of Agriculture, University of Peradeniya, Sri Lanka*). Any reuse, adaptation, or redistribution must cite the author and Zenodo DOI below:

> **L.P.T.S. Dayarathna** (2026). *Inter-Hemispheric Dynamical Coupling and Near-Equatorial Intensification of Twin Tropical Cyclones Bertrand and Kaani in the Indian Ocean (December 2026)*. Zenodo. https://doi.org/10.5281/zenodo.25224957

```bibtex
@techreport{Dayarathna2026TwinCyclones,
  author      = {{L.P.T.S. Dayarathna}},
  title       = {Inter-Hemispheric Dynamical Coupling and Near-Equatorial Intensification of Twin Tropical Cyclones Bertrand and Kaani in the Indian Ocean (December 2026)},
  institution = {Postgraduate Institute of Agriculture, University of Peradeniya, Sri Lanka},
  publisher   = {Zenodo},
  year        = {2026},
  month       = dec,
  doi         = {10.5281/zenodo.25224957},
  url         = {https://doi.org/10.5281/zenodo.25224957}
}
```

---

## Data Sources & Attribution

- **Satellite Imagery:** EUMETSAT Meteosat-9 SEVIRI Indian Ocean Data Coverage (`IODC, 45.5°E`), 9 December 2026.
- **Global NWP Analyses:** NOAA NCEP Global Forecast System (`GFS 0.25°`) via AWS Open Data Registry (`noaa-gfs-bdp-pds`) and ECMWF Integrated Forecasting System (`IFS 0.25°`) Open Data (`ecmwf-forecasts`).
