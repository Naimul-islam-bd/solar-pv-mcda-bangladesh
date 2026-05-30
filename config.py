"""
Configuration constants for the MCDA framework.

All thresholds, file paths, and CRS definitions live here so that
scenarios can be tuned without touching analysis code.
"""
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────
# Project paths
# ─────────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
FIGURES_DIR = PROJECT_ROOT / "figures"
RESULTS_DIR = PROJECT_ROOT / "results"

# Create output directories on import (idempotent)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ─────────────────────────────────────────────────────────────────────
# Default data layer filenames (relative to DATA_DIR)
# Users can override by passing explicit paths to load_all_layers().
# ─────────────────────────────────────────────────────────────────────
DEFAULT_FILES = {
    "gadm":     "gadm41_BGD.gpkg",
    "flood":    "bgd_nhr_floods_sparsso.shp",
    "cyclone":  "Buffers_ts.shp",
    "roads":    "gis_osm_roads_free_1.shp",
    "solar":    "PVOUT.tif",
}

# GADM v4.1 administrative-level-2 (district) layer name inside the gpkg
GADM_LAYER = "ADM_ADM_2"

# ─────────────────────────────────────────────────────────────────────
# Coordinate Reference Systems
# ─────────────────────────────────────────────────────────────────────
# EPSG:3106 — Gulshan 303 / Bangladesh Transverse Mercator
# Use for ALL area, distance, and buffer calculations.
BD_CRS = "EPSG:3106"

# EPSG:4326 — WGS84 lat/lon
# Use for raster sampling against PVOUT (which is delivered in 4326)
# and for final map rendering.
GEOGRAPHIC_CRS = "EPSG:4326"

# ─────────────────────────────────────────────────────────────────────
# Scenario thresholds
# ─────────────────────────────────────────────────────────────────────
# Road buffer distance (metres) — distance within which a site is
# considered grid-accessible. Smaller = stricter (premium near-grid sites).
ROAD_BUFFERS_M = {
    "strict":  1000,   # 1 km  → ~688 premium sites
    "relaxed": 3000,   # 3 km  → ~6,777 potential sites
}

# OSM road classes included in each scenario.
# OSM `fclass` taxonomy: trunk > primary > secondary > tertiary > unclassified
ROAD_CLASSES = {
    "strict":  ["trunk", "primary", "secondary"],
    "relaxed": ["trunk", "primary", "secondary", "tertiary"],
}

# Minimum polygon area (m²) to keep after intersection — filters out
# slivers / topology noise. 10,000 m² ≈ 1 hectare, a reasonable lower
# bound for a meaningful utility-scale PV parcel.
NOISE_THRESHOLD_M2 = 10_000

# Raster sampling: ignore PVOUT pixels ≤ this value (sea / no-data masking).
PVOUT_MIN_VALID = 0.0
