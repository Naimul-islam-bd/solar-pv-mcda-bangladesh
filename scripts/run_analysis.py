#!/usr/bin/env python
"""
End-to-end CLI for reproducing all paper figures.

Usage
-----
    python scripts/run_analysis.py --scenario both --export-figures --export-csv

By default this regenerates:
    figures/Figure_1_Strict_Sites_Map.png
    figures/Figure_2_Relaxed_Sites_Map.png
    figures/Figure_3_District_Top10.png
    results/strict_sites.csv
    results/relaxed_sites.csv
    results/district_summary.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Make `src` importable when running this script directly
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from src import (
    FIGURES_DIR,
    district_summary_table,
    load_all_layers,
    plot_district_bar,
    plot_sites_map,
    run_mcda,
)
from src.config import RESULTS_DIR


def _save_csv(gdf, path: Path) -> None:
    """Save a GeoDataFrame's tabular data + WKT geometry to CSV."""
    df = gdf.copy()
    df["geometry_wkt"] = df.geometry.to_wkt()
    df = df.drop(columns="geometry")
    df.to_csv(path, index=False)
    print(f"      wrote {path.relative_to(REPO_ROOT)}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reproduce paper figures end-to-end.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--scenario", choices=["strict", "relaxed", "both"], default="both",
        help="Which scenario(s) to run.",
    )
    parser.add_argument(
        "--no-solar", action="store_true",
        help="Skip PVOUT raster sampling (faster; geometric sites only).",
    )
    parser.add_argument(
        "--export-figures", action="store_true",
        help="Write PNG figures to figures/",
    )
    parser.add_argument(
        "--export-csv", action="store_true",
        help="Write CSV site lists and district summary to results/",
    )
    args = parser.parse_args()

    scenarios = ["strict", "relaxed"] if args.scenario == "both" else [args.scenario]

    # Districts are needed for both maps + district summary;
    # load once and reuse.
    print("Pre-loading basemap (districts) for plotting ...")
    districts = load_all_layers()["districts"]

    site_outputs = {}
    for scenario in scenarios:
        print(f"\n=== Scenario: {scenario.upper()} ===")
        sites = run_mcda(scenario=scenario, sample_solar=not args.no_solar)
        site_outputs[scenario] = sites

        if args.export_figures:
            fig_path = FIGURES_DIR / (
                f"Figure_{'1' if scenario == 'strict' else '2'}"
                f"_{scenario.title()}_Sites_Map.png"
            )
            plot_sites_map(
                sites,
                districts,
                title=(
                    f"Climate-resilient solar PV sites — {scenario.title()} scenario\n"
                    f"({len(sites)} candidate locations)"
                ),
                output=fig_path,
            )
            print(f"      wrote {fig_path.relative_to(REPO_ROOT)}")

        if args.export_csv:
            csv_path = RESULTS_DIR / f"{scenario}_sites.csv"
            _save_csv(sites, csv_path)

    # District summary uses the relaxed scenario by default (more
    # informative spatial coverage); fall back to whatever is available.
    print("\n=== District summary ===")
    summary_source = site_outputs.get("relaxed") or next(iter(site_outputs.values()))
    summary = district_summary_table(summary_source, districts)
    print(summary.head(10).to_string())

    if args.export_csv:
        sum_path = RESULTS_DIR / "district_summary.csv"
        summary.to_csv(sum_path)
        print(f"      wrote {sum_path.relative_to(REPO_ROOT)}")

    if args.export_figures:
        fig3_path = FIGURES_DIR / "Figure_3_District_Top10.png"
        plot_district_bar(summary, save_to=fig3_path)
        print(f"      wrote {fig3_path.relative_to(REPO_ROOT)}")

    print("\nAll done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
