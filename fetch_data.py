"""
Fetch and subset real operational ECMWF IFS 0.25° & NOAA GFS 0.25° atmospheric
analysis fields for Twin Tropical Cyclones Bertrand & Kaani (2026-12-09 12:00 UTC)
over the Indian Ocean (35°E–105°E, 25°S–25°N) using HTTP byte-range requests.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import eccodes
import numpy as np
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def make_session() -> requests.Session:
    s = requests.Session()
    retry = Retry(total=2, connect=2, read=2, backoff_factor=0.3, status_forcelist=[429, 500, 502, 503, 504])
    s.mount("https://", HTTPAdapter(pool_connections=10, pool_maxsize=10, max_retries=retry))
    return s

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

ECMWF_BASE = (
    "https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/"
    "20261209/12z/ifs/0p25/oper/20261209120000-0h-oper-fc"
)
GFS_BASE = (
    "https://noaa-gfs-bdp-pds.s3.amazonaws.com/"
    "gfs.20261209/12/atmos/gfs.t12z.pgrb2.0p25.f000"
)

# Target domain: Indian Ocean with padding for smooth cubic interpolation
LON_MIN, LON_MAX = 35.0, 105.0
LAT_MIN, LAT_MAX = -25.0, 25.0


def decode_grib_bytes(raw_bytes: bytes) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Decode a single GRIB2 message directly from bytes in memory."""
    gid = eccodes.codes_new_from_message(raw_bytes)
    try:
        ni = eccodes.codes_get(gid, "Ni")
        nj = eccodes.codes_get(gid, "Nj")
        lats = eccodes.codes_get_array(gid, "distinctLatitudes").astype(np.float64)
        lons = eccodes.codes_get_array(gid, "distinctLongitudes").astype(np.float64)
        vals = eccodes.codes_get_values(gid).reshape((nj, ni))
    finally:
        eccodes.codes_release(gid)

    lons = np.mod(lons, 360.0)
    sort_lon = np.argsort(lons)
    lons = lons[sort_lon]
    vals = vals[:, sort_lon]

    # Ensure latitude is ascending (-90 to +90)
    if lats[0] > lats[-1]:
        lats = lats[::-1]
        vals = vals[::-1, :]

    return lats, lons, vals


def subset_domain(
    lats: np.ndarray, lons: np.ndarray, field: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    lat_mask = (lats >= LAT_MIN) & (lats <= LAT_MAX)
    lon_mask = (lons >= LON_MIN) & (lons <= LON_MAX)
    return lats[lat_mask], lons[lon_mask], field[np.ix_(lat_mask, lon_mask)]


def fetch_ecmwf_fields() -> dict[str, np.ndarray]:
    print(f"Fetching ECMWF IFS 0.25° index: {ECMWF_BASE}.index")
    resp = requests.get(f"{ECMWF_BASE}.index", timeout=30)
    resp.raise_for_status()

    entries = [json.loads(line) for line in resp.text.splitlines() if line.strip()]

    wanted = {
        "u10": ("10u", "sfc", None),
        "v10": ("10v", "sfc", None),
        "msl": ("msl", "sfc", None),
        "tcwv": ("tcwv", "sfc", None),
        "u850": ("u", "pl", "850"),
        "v850": ("v", "pl", "850"),
        "vo850": ("vo", "pl", "850"),
        "u200": ("u", "pl", "200"),
        "v200": ("v", "pl", "200"),
        "d200": ("d", "pl", "200"),
    }

    out: dict[str, np.ndarray] = {}
    session = make_session()

    for key, (param, levtype, levelist) in wanted.items():
        match = None
        for e in entries:
            if e.get("param") == param and e.get("levtype") == levtype:
                if levelist is None or str(e.get("levelist")) == levelist:
                    match = e
                    break
        if match is None:
            print(f"  [WARN] Could not find {key} ({param}, {levtype}, {levelist}) in ECMWF index")
            continue

        offset = int(match["_offset"])
        length = int(match["_length"])
        headers = {"Range": f"bytes={offset}-{offset + length - 1}"}
        print(f"  Downloading ECMWF {key:6s} ({length / 1024:6.1f} KB)...")
        r = session.get(f"{ECMWF_BASE}.grib2", headers=headers, timeout=30)
        r.raise_for_status()
        lats, lons, vals = decode_grib_bytes(r.content)
        sub_lats, sub_lons, sub_vals = subset_domain(lats, lons, vals)
        out["lats"] = sub_lats
        out["lons"] = sub_lons
        out[key] = sub_vals.astype(np.float32)

    return out


def fetch_gfs_gust_and_wind(existing: dict[str, np.ndarray] | None = None) -> dict[str, np.ndarray]:
    print(f"Fetching NOAA GFS 0.25° index: {GFS_BASE}.idx", flush=True)
    resp = requests.get(f"{GFS_BASE}.idx", timeout=(6, 15))
    resp.raise_for_status()
    lines = [ln.strip() for ln in resp.text.splitlines() if ln.strip()]

    parsed = []
    for i, ln in enumerate(lines):
        parts = ln.split(":")
        start = int(parts[1])
        end = int(lines[i + 1].split(":")[1]) - 1 if i + 1 < len(lines) else None
        parsed.append((ln, start, end))

    targets = {
        "gfs_gust": ":GUST:surface:anl:",
        "gfs_u10": ":UGRD:10 m above ground:anl:",
        "gfs_v10": ":VGRD:10 m above ground:anl:",
        "gfs_msl": ":MSLET:mean sea level:anl:",
        "gfs_pwat": ":PWAT:entire atmosphere (considered as a single layer):anl:",
        "gfs_u850": ":UGRD:850 mb:anl:",
        "gfs_v850": ":VGRD:850 mb:anl:",
        "gfs_absv850": ":ABSV:850 mb:anl:",
        "gfs_u200": ":UGRD:200 mb:anl:",
        "gfs_v200": ":VGRD:200 mb:anl:",
    }

    out: dict[str, np.ndarray] = {}
    session = make_session()
    for key, token in targets.items():
        if existing and key in existing:
            continue
        found = [p for p in parsed if token in p[0]]
        if not found:
            continue
        _, start, end = found[0]
        range_hdr = f"bytes={start}-{end}" if end is not None else f"bytes={start}-"
        print(f"  Downloading GFS   {key:11s}...", flush=True)
        r = session.get(GFS_BASE, headers={"Range": range_hdr}, timeout=(6, 20))
        r.raise_for_status()
        lats, lons, vals = decode_grib_bytes(r.content)
        _, _, sub_vals = subset_domain(lats, lons, vals)
        out[key] = sub_vals.astype(np.float32)

    return out


def _safe_call(fn, arg):
    try:
        return fn(arg)
    except Exception as exc:
        print(f"  [WARN] {arg}: {exc}", flush=True)
        return None


def fetch_operational_tracks() -> dict[str, np.ndarray]:
    """Track minimum MSLET centers of Bertrand (SH) and Kaani (NH) across 12-hourly GFS analyses."""
    cycles = [
        ("20261207", "00"),
        ("20261207", "12"),
        ("20261208", "00"),
        ("20261208", "12"),
        ("20261209", "00"),
        ("20261209", "12"),
        ("20261210", "00"),
        ("20261210", "12"),
    ]
    b_track, k_track, labels = [], [], []
    print("Extracting 12-hourly operational GFS storm tracks in parallel (7–10 Dec 2026)...", flush=True)

    def _fetch_one(args: tuple[str, str]):
        ymd, hh = args
        sess = make_session()
        base = f"https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{ymd}/{hh}/atmos/gfs.t{hh}z.pgrb2.0p25.f000"
        idx_r = sess.get(f"{base}.idx", timeout=(6, 12))
        if idx_r.status_code != 200:
            return None
        lines = [ln.strip() for ln in idx_r.text.splitlines() if ln.strip()]
        msl_idx = next((i for i, ln in enumerate(lines) if ":MSLET:mean sea level:anl:" in ln), None)
        u10_idx = next((i for i, ln in enumerate(lines) if ":UGRD:10 m above ground:anl:" in ln), None)
        v10_idx = next((i for i, ln in enumerate(lines) if ":VGRD:10 m above ground:anl:" in ln), None)
        if msl_idx is None or u10_idx is None or v10_idx is None:
            return None

        def _get_slice(i_rec: int):
            s = int(lines[i_rec].split(":")[1])
            e = int(lines[i_rec + 1].split(":")[1]) - 1 if i_rec + 1 < len(lines) else None
            hdr = f"bytes={s}-{e}" if e is not None else f"bytes={s}-"
            rr = sess.get(base, headers={"Range": hdr}, timeout=(6, 15))
            rr.raise_for_status()
            return subset_domain(*decode_grib_bytes(rr.content))

        lats, lons, msl = _get_slice(msl_idx)
        _, _, u10 = _get_slice(u10_idx)
        _, _, v10 = _get_slice(v10_idx)
        msl_hpa = msl / 100.0
        w_kt = np.hypot(u10, v10) * 1.943844
        LON, LAT = np.meshgrid(lons, lats)

        sh = (LAT >= -16.0) & (LAT <= -1.5) & (LON >= 68.0) & (LON <= 92.0)
        bi, bj = np.unravel_index(np.argmin(np.where(sh, msl_hpa, np.inf)), msl_hpa.shape)
        b_box = (np.abs(LAT - lats[bi]) <= 2.5) & (np.abs(LON - lons[bj]) <= 2.5)
        b_pt = [lats[bi], lons[bj], msl_hpa[bi, bj], w_kt[b_box].max()]

        nh = (LAT >= 0.25) & (LAT <= 9.0) & (LON >= 68.0) & (LON <= 92.0)
        ki, kj = np.unravel_index(np.argmin(np.where(nh, msl_hpa, np.inf)), msl_hpa.shape)
        k_box = (np.abs(LAT - lats[ki]) <= 2.5) & (np.abs(LON - lons[kj]) <= 2.5)
        k_pt = [lats[ki], lons[kj], msl_hpa[ki, kj], w_kt[k_box].max()]
        return (f"{ymd[6:]} Dec {hh}Z", b_pt, k_pt)

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda c: _safe_call(_fetch_one, c), cycles))

    for res in results:
        if res is None:
            continue
        lbl, b_pt, k_pt = res
        labels.append(lbl)
        b_track.append(b_pt)
        k_track.append(k_pt)
        print(
            f"  {lbl:10s} | Bertrand: ({b_pt[0]:5.2f}°, {b_pt[1]:5.2f}°E, {b_pt[2]:6.1f} hPa, {b_pt[3]:5.1f} kt) "
            f"| Kaani: ({k_pt[0]:5.2f}°, {k_pt[1]:5.2f}°E, {k_pt[2]:6.1f} hPa, {k_pt[3]:5.1f} kt)",
            flush=True,
        )

    return {
        "track_bertrand": np.array(b_track, dtype=np.float32),
        "track_kaani": np.array(k_track, dtype=np.float32),
        "track_labels": np.array(labels),
    }


def summarize_storms(data: dict[str, np.ndarray]) -> None:
    lats = data["lats"]
    lons = data["lons"]
    LON, LAT = np.meshgrid(lons, lats)
    wspd_ms = np.hypot(data["u10"], data["v10"])
    wspd_kmh = wspd_ms * 3.6
    wspd_kt = wspd_ms * 1.943844
    msl_hpa = data["msl"] / 100.0

    # Bertrand search box (SH: 15S..1S, 70E..88E)
    sh_mask = (LAT >= -15.0) & (LAT <= -1.0) & (LON >= 70.0) & (LON <= 88.0)
    sh_msl = np.where(sh_mask, msl_hpa, np.inf)
    bi, bj = np.unravel_index(np.argmin(sh_msl), sh_msl.shape)
    b_box = (np.abs(LAT - lats[bi]) <= 2.5) & (np.abs(LON - lons[bj]) <= 2.5)

    # Kaani search box (NH: 0.2N..10N, 70E..86E)
    nh_mask = (LAT >= 0.25) & (LAT <= 10.0) & (LON >= 70.0) & (LON <= 86.0)
    nh_msl = np.where(nh_mask, msl_hpa, np.inf)
    ki, kj = np.unravel_index(np.argmin(nh_msl), nh_msl.shape)
    k_box = (np.abs(LAT - lats[ki]) <= 2.5) & (np.abs(LON - lons[kj]) <= 2.5)

    print("\n=== Operational 0.25° Analysis Summary (2026-12-09 12:00 UTC) ===")
    print(
        f"Cyclone Bertrand (SH): center=({lats[bi]:.2f}°, {lons[bj]:.2f}°E), "
        f"min MSLP={msl_hpa[bi, bj]:.1f} hPa, "
        f"0.25°-grid max 10m wind={wspd_kmh[b_box].max():.1f} km/h ({wspd_kt[b_box].max():.1f} kt)"
    )
    print(
        f"Cyclone Kaani    (NH): center=({lats[ki]:.2f}°, {lons[kj]:.2f}°E), "
        f"min MSLP={msl_hpa[ki, kj]:.1f} hPa, "
        f"0.25°-grid max 10m wind={wspd_kmh[k_box].max():.1f} km/h ({wspd_kt[k_box].max():.1f} kt)"
    )
    if "gfs_gust" in data:
        g_kmh = data["gfs_gust"] * 3.6
        print(
            f"GFS 0.25° peak surface gust: Bertrand={g_kmh[b_box].max():.1f} km/h, "
            f"Kaani={g_kmh[k_box].max():.1f} km/h"
        )
    eq_mask = (np.abs(LAT) <= 1.5) & (LON >= 65.0) & (LON <= 85.0)
    print(
        f"Equatorial Westerly Wind Burst (|lat|<=1.5°, 65-85°E): "
        f"max u10={data['u10'][eq_mask].max():.1f} m/s ({data['u10'][eq_mask].max()*3.6:.1f} km/h)"
    )


def main() -> None:
    out_path = DATA_DIR / "indian_ocean_20261209_12z.npz"
    if out_path.exists():
        raw = np.load(out_path, allow_pickle=True)
        data = {k: raw[k] for k in raw.files}
        print(f"Loaded cached keys from {out_path.name}: {list(data.keys())}")
    else:
        data = {}

    if "vo850" not in data:
        data.update(fetch_ecmwf_fields())
    if "gfs_absv850" not in data:
        data.update(fetch_gfs_gust_and_wind(data))
    if "track_bertrand" not in data:
        data.update(fetch_operational_tracks())

    np.savez_compressed(out_path, **data)
    print(f"\nSaved dataset -> {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")
    summarize_storms(data)


if __name__ == "__main__":
    main()
