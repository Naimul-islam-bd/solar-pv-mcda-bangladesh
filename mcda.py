"""
End-to-end MCDA pipeline.

Wraps the data → risk → infrastructure → solar steps into a single
function so that scenarios can be run reproducibly from one call.
"""
from __future__ import annotations

from typing import Literal

import geopandas as gpd

from src.config import ROAD_BUFFERS_M, ROAD_CLASSES
from src.data_loader import load_all_layers
from src.infrastructure import (
    build_road_buffer,
    filter_roads,
    intersect_with_corridor,
)
from src.risk_analysis import compute_safe_zones
from src.solar_extraction import sample_pvout

Scenario = Literal["strict", "relaxed"]


def run_mcda(
    scenario: Scenario = "strict",
    sample_solar: bool = True,
    verbose: bool = True,
) -> gpd.GeoDataFrame:
    """
    Run the full MCDA pipeline for one scenario.

    Parameters
    ----------
    scenario : {"strict", "relaxed"}
        - ``strict``  : 1 km buffer, trunk/primary/secondary roads
                        → ~688 premium near-grid sites.
        - ``relaxed`` : 3 km buffer, includes tertiary roads
                        → ~6,777 potential sites.
    sample_solar : bool
        If True, attach a per-site mean PVOUT column (`solar_kwh`).
        Skip when only the geometric site list is needed (faster).
    verbose : bool
        Print step-by-step progress diagnostics.

    Returns
    -------
    GeoDataFrame of candidate sites, in geographic CRS (EPSG:4326)
    ready for plotting on web/basemap backgrounds.
    """
    if scenario not in ROAD_BUFFERS_M:
        raise ValueError(
            f"Unknown scenario {scenario!r}. "
            f"Choose one of: {list(ROAD_BUFFERS_M)}"
        )

    def log(msg: str) -> None:
        if verbose:
            print(msg)

    log(f"[1/5] Loading geospatial layers ...")
    layers = load_all_layers()
    districts  = layers["districts"]
    flood      = layers["flood"]
    cyclone    = layers["cyclone"]
    roads      = layers["roads"]
    solar_path = layers["solar_path"]
    log(
        f"      districts={len(districts)}, "
        f"flood={len(flood)}, cyclone={len(cyclone)}, roads={len(roads)}"
    )

    log(f"[2/5] Computing hazard-free safe zones ...")
    safe_zones = compute_safe_zones(districts, flood, cyclone)
    log(f"      {len(safe_zones)} safe-zone polygons")

    log(
        f"[3/5] Filtering roads ({', '.join(ROAD_CLASSES[scenario])}) "
        f"and buffering ({ROAD_BUFFERS_M[scenario]} m) ..."
    )
    selected_roads = filter_roads(roads, ROAD_CLASSES[scenario])
    corridor = build_road_buffer(selected_roads, ROAD_BUFFERS_M[scenario])
    log(f"      {len(selected_roads)} road segments retained")

    log(f"[4/5] Intersecting safe zones with road corridor ...")
    candidates = intersect_with_corridor(safe_zones, corridor)
    log(f"      {len(candidates)} candidate sites after noise filtering")

    if sample_solar:
        log(f"[5/5] Sampling PVOUT per candidate site ...")
        sites = sample_pvout(candidates, solar_path)
        n_valid = sites["solar_kwh"].notna().sum()
        log(f"      {n_valid}/{len(sites)} sites have valid solar data")
    else:
        log(f"[5/5] Skipping solar sampling (sample_solar=False)")
        from src.config import GEOGRAPHIC_CRS
        sites = candidates.to_crs(GEOGRAPHIC_CRS)

    log(f"      Done. Scenario={scenario!r}, total sites={len(sites)}")
    return sites
