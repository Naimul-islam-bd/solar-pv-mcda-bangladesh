"""
Climate-hazard exclusion.

Combines flood and cyclone hazards into a single risk envelope, then
subtracts that envelope from the national district footprint to yield
*safe zones* — the set of locations not exposed to either hazard in
the available historical record.
"""
from __future__ import annotations

import geopandas as gpd


def compute_safe_zones(
    districts: gpd.GeoDataFrame,
    flood: gpd.GeoDataFrame,
    cyclone: gpd.GeoDataFrame,
) -> gpd.GeoDataFrame:
    """
    Compute hazard-free safe zones.

    safe_zones = districts − (flood ∪ cyclone)

    Parameters
    ----------
    districts : GeoDataFrame
        National administrative boundaries (GADM admin-2).
    flood : GeoDataFrame
        Flood inundation zones (SPARSSO).
    cyclone : GeoDataFrame
        Cyclone storm-track buffers (Bay of Bengal historical events).

    Returns
    -------
    GeoDataFrame with the same CRS as `districts`, containing only
    polygons unaffected by either hazard layer.

    Notes
    -----
    All three inputs MUST already share the same projected CRS
    (typically EPSG:3106 for Bangladesh). Mixing geographic and
    projected CRS in an overlay silently produces wrong areas.
    """
    if not (districts.crs == flood.crs == cyclone.crs):
        raise ValueError(
            f"CRS mismatch: districts={districts.crs}, "
            f"flood={flood.crs}, cyclone={cyclone.crs}. "
            f"Reproject all layers to a common projected CRS first."
        )

    # Union the two hazard layers into a single risk envelope.
    risk_union = gpd.overlay(flood, cyclone, how="union")

    # Subtract the risk envelope from the national footprint.
    safe_zones = gpd.overlay(districts, risk_union, how="difference")

    return safe_zones
