"""
Visualization utilities.

Produces the three paper figures and one summary table:
- Figure 1 / 2 : national map of selected sites (strict / relaxed)
- Figure 3     : top-10 districts by suitable area
- Table 1      : district-wise suitable area in km²
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

from src.config import BD_CRS, FIGURES_DIR, GEOGRAPHIC_CRS

# Consistent typography for all figures.
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size":   11,
    "axes.titlesize":  13,
    "axes.titleweight": "bold",
    "axes.labelsize":  11,
    "legend.fontsize": 10,
    "figure.dpi": 100,
})


# ─────────────────────────────────────────────────────────────────────
# Figure 1 / 2 — national site map
# ─────────────────────────────────────────────────────────────────────
def plot_sites_map(
    sites: gpd.GeoDataFrame,
    districts: gpd.GeoDataFrame,
    title: str,
    output: Path | str,
    colour_column: Optional[str] = "solar_kwh",
    figsize: tuple[float, float] = (12, 15),
) -> Path:
    """
    Render a national map showing the basemap + selected sites.

    Parameters
    ----------
    sites : GeoDataFrame
        Output of `run_mcda`. Will be reprojected to geographic CRS.
    districts : GeoDataFrame
        District basemap for grey background polygons.
    title : str
        Figure title (also used as the suptitle).
    output : Path | str
        Output PNG path.
    colour_column : str, optional
        Column to colour sites by (e.g. ``solar_kwh``). If absent or
        the column is missing, sites are plotted in a flat colour.
    figsize : tuple
        Matplotlib figure size in inches.

    Returns
    -------
    Path of the saved figure.
    """
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor("white")

    # Basemap
    districts.to_crs(GEOGRAPHIC_CRS).plot(
        ax=ax, color="#f0f0f0", edgecolor="#888888", linewidth=0.4,
    )

    # Sites
    sites_geo = sites.to_crs(GEOGRAPHIC_CRS)
    if colour_column and colour_column in sites_geo.columns and sites_geo[colour_column].notna().any():
        sites_geo.plot(
            ax=ax,
            column=colour_column,
            cmap="autumn_r",
            legend=True,
            legend_kwds={"label": "Solar PVOUT (kWh/kWp/day)", "shrink": 0.5},
            alpha=0.75,
        )
    else:
        sites_geo.plot(ax=ax, color="#c0392b", alpha=0.65, markersize=4,
                       label=f"Selected sites (n={len(sites_geo)})")
        ax.legend(loc="upper right", framealpha=0.9)

    ax.set_title(title)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.grid(True, linestyle="--", alpha=0.3)

    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return output


# ─────────────────────────────────────────────────────────────────────
# Table 1 + Figure 3 — district summary
# ─────────────────────────────────────────────────────────────────────
def district_summary_table(
    sites: gpd.GeoDataFrame,
    districts: gpd.GeoDataFrame,
    district_name_col: str = "NAME_2",
) -> pd.DataFrame:
    """
    Aggregate suitable area per district.

    Parameters
    ----------
    sites : GeoDataFrame
        Candidate sites (any CRS; reprojected internally to BD_CRS so
        area is computed in m²).
    districts : GeoDataFrame
        Admin-2 polygons containing the ``district_name_col``.
    district_name_col : str
        Column name in ``districts`` holding the district label.

    Returns
    -------
    DataFrame indexed by district name with one column,
    ``area_sqkm``, sorted descending.
    """
    sites_bd = sites.to_crs(BD_CRS)
    districts_bd = districts.to_crs(BD_CRS)[[district_name_col, "geometry"]]

    joined = gpd.sjoin(
        sites_bd, districts_bd, how="inner", predicate="intersects",
    )
    joined["area_sqkm"] = joined.geometry.area / 1_000_000

    summary = (
        joined.groupby(district_name_col)["area_sqkm"]
              .sum()
              .sort_values(ascending=False)
              .to_frame()
    )
    summary.index.name = "District"
    return summary


def plot_district_bar(
    summary: pd.DataFrame,
    save_to: Path | str | None = None,
    top_n: int = 10,
    title: str = "Top 10 districts by climate-resilient solar-suitable area",
    color: str = "#1d7676",
) -> Path | None:
    """
    Bar chart of the top-N districts by suitable area.

    Parameters
    ----------
    summary : DataFrame
        Output of `district_summary_table` (indexed by district name).
    save_to : Path | str, optional
        Output PNG path. If None, the figure is shown inline (notebook use)
        and no file is written.
    top_n : int
        Number of top districts to plot.
    title : str
        Figure title.
    color : str
        Bar colour (hex or any matplotlib-valid colour spec).

    Returns
    -------
    Path of the saved figure, or None if save_to was not provided.
    """
    top = summary.head(top_n)

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("white")

    top["area_sqkm"].plot(kind="bar", color=color, ax=ax)
    ax.set_title(title)
    ax.set_xlabel("District")
    ax.set_ylabel("Suitable area (km²)")
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

    plt.tight_layout()

    if save_to is not None:
        save_to = Path(save_to)
        save_to.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_to, dpi=300, bbox_inches="tight")
        plt.close(fig)
        return save_to

    plt.show()
    return None
