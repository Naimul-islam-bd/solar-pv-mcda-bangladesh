#!/usr/bin/env python
"""
Guided data downloader.

Some of the input layers (GADM, OSM, Global Solar Atlas) can be fetched
directly; others (SPARSSO flood, cyclone storm-track buffers) require
manual download because their hosts gate access behind portals or
agreements. This script handles what it can and prints instructions
for the rest.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import requests

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)


def _download(url: str, dest: Path, label: str) -> bool:
    """Stream a URL to disk with basic feedback. Returns True on success."""
    if dest.exists():
        print(f"  [skip] {label}: already present at {dest.name}")
        return True

    print(f"  [...] {label}: {url}")
    try:
        with requests.get(url, stream=True, timeout=60) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_content(chunk_size=1 << 14):
                    if chunk:
                        f.write(chunk)
        print(f"  [ok]  {label}: saved to {dest.name}")
        return True
    except requests.RequestException as e:
        print(f"  [err] {label}: {e}")
        if dest.exists():
            dest.unlink()
        return False


def fetch_gadm() -> None:
    """GADM v4.1 Bangladesh GeoPackage."""
    print("\n[1/5] GADM v4.1 (administrative boundaries)")
    url = "https://geodata.ucdavis.edu/gadm/gadm4.1/gpkg/gadm41_BGD.gpkg"
    _download(url, DATA_DIR / "gadm41_BGD.gpkg", "GADM gpkg")


def fetch_osm_roads() -> None:
    """OSM Bangladesh roads via Geofabrik."""
    print("\n[2/5] OpenStreetMap roads (Geofabrik Bangladesh extract)")
    url = "https://download.geofabrik.de/asia/bangladesh-latest-free.shp.zip"
    zip_path = DATA_DIR / "bangladesh-osm.zip"

    if not _download(url, zip_path, "Geofabrik OSM zip"):
        return

    print("  [...] extracting roads shapefile components ...")
    with zipfile.ZipFile(zip_path) as zf:
        members = [
            n for n in zf.namelist()
            if n.startswith("gis_osm_roads_free_1")
        ]
        for m in members:
            zf.extract(m, DATA_DIR)
        print(f"  [ok]  extracted {len(members)} files")


def manual_instructions() -> None:
    """Print download instructions for inputs that can't be auto-fetched."""
    print("\n[3/5] SPARSSO flood inundation zones — MANUAL")
    print("  Source: Bangladesh Space Research and Remote Sensing Organization")
    print("  Reach out to SPARSSO directly, or use the equivalent flood-extent")
    print("  layer from HDX: https://data.humdata.org/dataset?q=bangladesh+flood")
    print("  Expected filename: bgd_nhr_floods_sparsso.shp")

    print("\n[4/5] Cyclone storm-track buffers — DERIVED")
    print("  Source: IBTrACS (NOAA) https://www.ncei.noaa.gov/products/international-best-track-archive")
    print("  Derivation: filter to North Indian Ocean basin, buffer each")
    print("  track segment by hazard radius (e.g. 50 km), dissolve. See")
    print("  docs/cyclone_buffer_methodology.md for the full procedure.")
    print("  Expected filename: Buffers_ts.shp")

    print("\n[5/5] Solar PVOUT raster — MANUAL (free, registration required)")
    print("  Source: Global Solar Atlas https://globalsolaratlas.info")
    print("  1. Sign in (free)")
    print("  2. Download the Bangladesh PVOUT GeoTIFF (CC BY 4.0)")
    print("  3. Rename to PVOUT.tif and place in data/")


def main() -> int:
    print("=" * 64)
    print(" Solar PV MCDA — Data downloader")
    print("=" * 64)
    print(f" Target directory: {DATA_DIR}")

    fetch_gadm()
    fetch_osm_roads()
    manual_instructions()

    print("\n" + "=" * 64)
    print(" Done. Verify data/ contents, then run:")
    print("   python scripts/run_analysis.py --scenario both --export-figures --export-csv")
    print("=" * 64)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
