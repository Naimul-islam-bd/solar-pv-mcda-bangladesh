"""
Climate-Resilient Solar PV Siting in Bangladesh
================================================

A reproducible Multi-Criteria Decision Analysis (MCDA) framework for
identifying climate-resilient sites for utility-scale solar photovoltaic
deployment in Bangladesh.

Author : Naimul Islam <naimul.islam.bangladesh@gmail.com>
License: MIT
"""
from src.config import (
    BD_CRS,
    GEOGRAPHIC_CRS,
    ROAD_BUFFERS_M,
    ROAD_CLASSES,
    NOISE_THRESHOLD_M2,
    DATA_DIR,
    FIGURES_DIR,
    RESULTS_DIR,
)
from src.data_loader import load_all_layers
from src.risk_analysis import compute_safe_zones
from src.infrastructure import filter_roads, build_road_buffer, intersect_with_corridor
from src.solar_extraction import sample_pvout
from src.mcda import run_mcda
from src.visualization import plot_sites_map, plot_district_bar, district_summary_table

__version__ = "0.1.0"
__author__ = "Naimul Islam"

__all__ = [
    "BD_CRS",
    "GEOGRAPHIC_CRS",
    "ROAD_BUFFERS_M",
    "ROAD_CLASSES",
    "NOISE_THRESHOLD_M2",
    "DATA_DIR",
    "FIGURES_DIR",
    "RESULTS_DIR",
    "load_all_layers",
    "compute_safe_zones",
    "filter_roads",
    "build_road_buffer",
    "intersect_with_corridor",
    "sample_pvout",
    "run_mcda",
    "plot_sites_map",
    "plot_district_bar",
    "district_summary_table",
]
