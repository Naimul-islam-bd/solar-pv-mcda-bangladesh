"""
Data loading utilities.

Loads all five required GIS layers, reprojects every vector layer to
the Bangladesh TM CRS (EPSG:3106), and applies a zero-width buffer to
fix invalid geometries (a common issue with national-scale open-data
shapefiles).
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import geopandas as gpd

from src.config import (
    BD_CRS,
    DATA_DIR,
    DEFAULT_FILES,
    GADM_LAYER,
)


def _resolve(path: Optional[Path], default_name: str) -> Path:
    """Resolve a path: explicit override, else DATA_DIR / default_name."""
    if path is not None:
        return Path(path)
    return DATA_DIR / default_name


def _load_vector(path: Path, layer: Optional[str] = None) -> gpd.GeoDataFrame:
    """
    Load a vector layer, reproject to BD_CRS, and clean invalid geometries.

    Parameters
    ----------
    path : Path
        Path to a .shp, .gpkg, or other Fiona-readable vector file.
    layer : str, optional
        Layer name for multi-layer formats (e.g. GeoPackage).

    Returns
    -------
    GeoDataFrame in BD_CRS with valid geometries.
    """
    gdf = gpd.read_file(path, layer=layer) if layer else gpd.read_file(path)
    gdf = gdf.to_crs(BD_CRS)
    # buffer(0) fixes self-intersections, slivers, and invalid rings —
    # a routine cleanup step before any overlay operation.
    gdf["geometry"] = gdf.geometry.buffer(0)
    return gdf


def load_all_layers(
    data_dir: Path | None = None,
    files: Dict[str, str] | None = None,
) -> Dict[str, gpd.GeoDataFrame | Path]:
    """
    Load all five MCDA input layers.

    Parameters
    ----------
    data_dir : Path, optional
        Override the default `data/` directory.
    files : dict, optional
        Override individual filenames. Keys: ``gadm``, ``flood``,
        ``cyclone``, ``roads``, ``solar``.

    Returns
    -------
    dict with keys:
        - ``districts``  : GeoDataFrame  (GADM admin-2)
        - ``flood``      : GeoDataFrame  (SPARSSO inundation zones)
        - ``cyclone``    : GeoDataFrame  (cyclone storm-track buffers)
        - ``roads``      : GeoDataFrame  (OSM roads)
        - ``solar_path`` : Path           (PVOUT raster, kept on disk for
                                           windowed sampling)

    Notes
    -----
    The solar raster is intentionally NOT loaded into memory — rasterio
    benefits from lazy windowed reads when sampling sparse polygons.
    """
    files = files or DEFAULT_FILES
    base = Path(data_dir) if data_dir else DATA_DIR

    districts = _load_vector(base / files["gadm"], layer=GADM_LAYER)
    flood     = _load_vector(base / files["flood"])
    cyclone   = _load_vector(base / files["cyclone"])
    roads     = _load_vector(base / files["roads"])

    solar_path = base / files["solar"]
    if not solar_path.exists():
        raise FileNotFoundError(
            f"PVOUT raster not found at {solar_path}. "
            f"Run `python scripts/download_data.py` to fetch open-data inputs."
        )

    return {
        "districts":  districts,
        "flood":      flood,
        "cyclone":    cyclone,
        "roads":      roads,
        "solar_path": solar_path,
    }
