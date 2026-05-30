"""
Solar resource sampling.

Given a set of candidate site polygons and a PVOUT raster (kWh/kWp/day),
compute the mean PVOUT inside each polygon — masking out no-data and
non-positive pixels.
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask

from src.config import GEOGRAPHIC_CRS, PVOUT_MIN_VALID


def _safe_mean(arr: np.ndarray, min_valid: float) -> float:
    """Mean of values strictly greater than ``min_valid`` (no-data safe)."""
    valid = arr[arr > min_valid]
    return float(np.mean(valid)) if valid.size else float("nan")


def sample_pvout(
    sites: gpd.GeoDataFrame,
    raster_path: Path,
    min_valid: float = PVOUT_MIN_VALID,
    column_name: str = "solar_kwh",
) -> gpd.GeoDataFrame:
    """
    Sample the mean PVOUT value inside each polygon.

    Parameters
    ----------
    sites : GeoDataFrame
        Candidate sites (any CRS — reprojected to the raster CRS
        internally so this is safe to call with sites in EPSG:3106).
    raster_path : Path
        Path to the PVOUT GeoTIFF (typically WGS84, EPSG:4326).
    min_valid : float
        Pixels ≤ this value are treated as no-data and excluded.
    column_name : str
        Output column name for the per-site mean PVOUT.

    Returns
    -------
    GeoDataFrame with the original geometry + a new ``column_name``
    column carrying the mean PVOUT (NaN where no valid pixels intersect).

    Notes
    -----
    Sampling is per-polygon and serial. For very large candidate sets
    (>50k polygons) consider parallelising with `joblib.Parallel` —
    each call to `rasterio.mask.mask` is independent.
    """
    sites_geo = sites.to_crs(GEOGRAPHIC_CRS).copy()

    with rasterio.open(raster_path) as src:
        means = []
        for geom in sites_geo.geometry:
            try:
                arr, _ = mask(src, [geom], crop=True)
                means.append(_safe_mean(arr[0], min_valid))
            except (ValueError, IndexError):
                # Polygon falls entirely outside the raster footprint
                # or yields an empty window — record as NaN.
                means.append(float("nan"))

    sites_geo[column_name] = means
    return sites_geo
