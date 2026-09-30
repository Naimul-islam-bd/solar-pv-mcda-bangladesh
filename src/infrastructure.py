"""
Grid-accessibility analysis via road-network proximity.

Utility-scale solar deployment depends on transmission and access
infrastructure. We approximate grid accessibility by proximity to
major roads — a defensible proxy given Bangladesh's road and
power-line corridors are often co-located.
"""
from __future__ import annotations

from typing import Iterable

import geopandas as gpd

from src.config import BD_CRS, NOISE_THRESHOLD_M2


def filter_roads(
    roads: gpd.GeoDataFrame,
    road_classes: Iterable[str],
) -> gpd.GeoDataFrame:
    """
    Subset an OSM road layer to a chosen set of functional classes.

    Parameters
    ----------
    roads : GeoDataFrame
        Full OSM road network (must contain an ``fclass`` column).
    road_classes : iterable of str
        OSM ``fclass`` values to keep — e.g.
        ``["trunk", "primary", "secondary"]`` for the strict scenario.

    Returns
    -------
    Filtered GeoDataFrame.
    """
    if "fclass" not in roads.columns:
        raise KeyError(
            "Roads layer is missing the 'fclass' column. "
            "Expected an OSM/Geofabrik-derived shapefile."
        )
    return roads[roads["fclass"].isin(list(road_classes))].copy()


def build_road_buffer(
    roads: gpd.GeoDataFrame,
    buffer_m: float,
) -> gpd.GeoDataFrame:
    """
    Build a single dissolved buffer corridor around the road network.

    Parameters
    ----------
    roads : GeoDataFrame
        Pre-filtered road network (must be in a projected CRS so the
        buffer distance is in metres).
    buffer_m : float
        Buffer distance in metres (e.g. 1000 for strict, 3000 for relaxed).

    Returns
    -------
    GeoDataFrame with one row whose geometry is the dissolved buffer.
    """
    if roads.crs is None or roads.crs.is_geographic:
        raise ValueError(
            "build_road_buffer requires a projected CRS (e.g. EPSG:3106). "
            "Reproject the roads layer before buffering."
        )

    buffered = roads.geometry.buffer(buffer_m)
    corridor = gpd.GeoDataFrame(geometry=buffered).set_crs(roads.crs)
    return corridor


def intersect_with_corridor(
    safe_zones: gpd.GeoDataFrame,
    corridor: gpd.GeoDataFrame,
    drop_below_m2: float = NOISE_THRESHOLD_M2,
) -> gpd.GeoDataFrame:
    """
    Intersect safe zones with the road corridor and drop tiny slivers.

    Parameters
    ----------
    safe_zones : GeoDataFrame
        Hazard-free zones from `compute_safe_zones`.
    corridor : GeoDataFrame
        Road buffer corridor from `build_road_buffer`.
    drop_below_m2 : float
        Minimum polygon area (m²) to retain. Defaults to 10,000 m²
        (1 hectare) — removes topology noise without discarding
        meaningful parcels.

    Returns
    -------
    GeoDataFrame of candidate sites, with a derived ``area_m2`` column.
    """
    candidates = safe_zones.overlay(corridor, how="intersection")
    candidates["area_m2"] = candidates.geometry.area
    candidates = candidates[candidates["area_m2"] > drop_below_m2].copy()
    candidates = candidates.reset_index(drop=True)
    return candidates
