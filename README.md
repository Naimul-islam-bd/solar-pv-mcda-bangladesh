# Climate-Resilient Solar PV Siting in Bangladesh

**Geospatial Optimization of Utility-Scale Solar Power Siting under Climate-Risk Exclusion: A Reproducible Multi-Criteria Decision Analysis using Python**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status: Manuscript in Preparation](https://img.shields.io/badge/manuscript-in%20preparation-orange)]()
[![Made with Geopandas](https://img.shields.io/badge/made%20with-geopandas-green)](https://geopandas.org)

---

## Summary

This repository implements an **open-source, fully reproducible Multi-Criteria Decision Analysis (MCDA) framework** to identify climate-resilient sites for utility-scale solar photovoltaic (PV) deployment across Bangladesh. The framework integrates:

- **Administrative boundaries** — GADM v4.1 district-level polygons
- **Flood hazard exclusion** — SPARSSO national flood inundation zones
- **Cyclone hazard exclusion** — historical storm-track buffers covering major Bay of Bengal events
- **Road accessibility** — OpenStreetMap road network proximity buffers, used as a proxy for grid and construction access
- **Solar resource quality** — Global Solar Atlas PVOUT raster (kWh/kWp/day)

The MCDA is exclusion-based: hazard layers remove unsafe land, a road buffer keeps accessible land, and mean PVOUT is then sampled for each remaining site so candidates can be compared and ranked.

All processing is performed in `EPSG:3106` (Bangladesh Transverse Mercator) using only **open-source Python tooling** — Geopandas, Shapely, Rasterio. No proprietary GIS software is required.

## Key Findings

| Scenario | Road Class | Buffer | Suitable Sites |
|---|---|---|---|
| **Strict** | Trunk, primary, secondary | 1 km | **688** premium sites |
| **Relaxed** | Trunk, primary, secondary, tertiary | 3 km | **6,777** potential sites |

The dual-scenario design lets policymakers trade off between **near-grid premium sites** (low transmission cost, immediate deployment) and a **wider candidate pool** (greater spatial flexibility, longer-term planning horizon).

## Methodology

```
┌─────────────────────────────────────────────────────────────────┐
│  STEP 1: LOAD GEOSPATIAL LAYERS                                 │
│    GADM districts • SPARSSO flood • Cyclone buffers • OSM roads │
│    → reproject all to EPSG:3106                                 │
├─────────────────────────────────────────────────────────────────┤
│  STEP 2: HAZARD EXCLUSION                                       │
│    safe_zones = districts − (flood ∪ cyclone)                   │
├─────────────────────────────────────────────────────────────────┤
│  STEP 3: GRID-ACCESSIBILITY FILTER                              │
│    candidate_sites = safe_zones ∩ road_buffer                   │
├─────────────────────────────────────────────────────────────────┤
│  STEP 4: SOLAR RESOURCE SAMPLING                                │
│    For each candidate, sample mean PVOUT from raster            │
├─────────────────────────────────────────────────────────────────┤
│  STEP 5: NOISE FILTERING & DISTRICT AGGREGATION                 │
│    Drop fragments < 10,000 m² • Spatial join to districts       │
│    → Final ranked list of suitable sites per district           │
└─────────────────────────────────────────────────────────────────┘
```

## Repository Structure

```
solar-pv-mcda-bangladesh/
├── README.md                     ← you are here
├── LICENSE                       ← MIT
├── CITATION.cff                  ← citation metadata
├── requirements.txt              ← pip dependencies
├── environment.yml               ← conda alternative
├── .gitignore
│
├── src/                          ← reusable Python package
│   ├── __init__.py
│   ├── config.py                 ← CRS, paths, thresholds (single source of truth)
│   ├── data_loader.py            ← load + reproject GIS layers
│   ├── risk_analysis.py          ← flood + cyclone hazard union, safe zones
│   ├── infrastructure.py         ← road buffering, intersection
│   ├── solar_extraction.py       ← raster sampling per polygon
│   ├── mcda.py                   ← end-to-end MCDA pipeline
│   └── visualization.py          ← maps, charts, district tables
│
├── notebooks/                    ← step-by-step research notebooks
│   ├── 01_data_inspection.ipynb
│   ├── 02_strict_scenario.ipynb        ← 688 sites
│   ├── 03_relaxed_scenario.ipynb       ← 6,777 sites
│   └── 04_district_analysis.ipynb      ← top-10 districts, Figure 3
│
├── scripts/                      ← command-line entry points
│   ├── download_data.py          ← guided download of all open data
│   └── run_analysis.py           ← reproduce paper figures end-to-end
│
├── data/                         ← raw GIS layers (not tracked; see data/README.md)
├── figures/                      ← generated maps + plots
├── results/                      ← CSV exports of suitable-site lists
└── docs/                         ← extended methodology notes
```

## Installation

```bash
# Clone
git clone https://github.com/Naimul-islam-bd/solar-pv-mcda-bangladesh.git
cd solar-pv-mcda-bangladesh

# Option A — pip (recommended for Linux/macOS with libgeos installed)
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Option B — conda (recommended for Windows; bundles GDAL/GEOS binaries)
conda env create -f environment.yml
conda activate solar-mcda
```

**Tested on:** Python 3.10–3.12, Geopandas 0.14+, Rasterio 1.3+, Shapely 2.0+.

## Data

The framework uses **only publicly available, open-licensed datasets**. See [`data/README.md`](data/README.md) for full download links, license terms, and the auto-download script.

| Dataset | Source | License |
|---|---|---|
| Administrative boundaries (GADM v4.1) | [gadm.org](https://gadm.org) | Free for academic / non-commercial use |
| Flood inundation zones | SPARSSO Bangladesh / HDX | Open data |
| Cyclone storm tracks | IBTrACS (NOAA) + custom buffer | Open data |
| Road network | OpenStreetMap via Geofabrik | ODbL 1.0 |
| Solar PVOUT raster | [Global Solar Atlas](https://globalsolaratlas.info) | CC BY 4.0 |

To download everything in one go:

```bash
python scripts/download_data.py
```

## Reproducing the Paper

### Quickest path — single command

```bash
python scripts/run_analysis.py --scenario both --export-figures --export-csv
```

This regenerates all paper figures into `figures/` and writes ranked-site CSV tables to `results/`.

### Notebook walk-through (recommended for reviewers)

```bash
jupyter lab notebooks/
```

Run notebooks 01 → 04 in order. Each notebook is self-contained, prints intermediate diagnostics, and saves outputs to `figures/` or `results/`.

## Results

Generated artefacts (all reproducible from the data + code in this repo):

- `figures/Figure_1_Strict_Sites_Map.png` — 688 premium sites (strict scenario)
- `figures/Figure_2_Relaxed_Sites_Map.png` — 6,777 potential sites (relaxed scenario)
- `figures/Figure_3_District_Top10.png` — top-10 districts by suitable area
- `results/strict_sites.csv` — geometry + mean PVOUT per site (strict)
- `results/relaxed_sites.csv` — geometry + mean PVOUT per site (relaxed)
- `results/district_summary.csv` — per-district suitable area aggregations

## Citation

If you use this code or methodology, please cite:

```bibtex
@unpublished{islam2026solarpv,
  author = {Islam, Naimul},
  title  = {Geospatial Optimization of Climate-Resilient Solar Power Siting
            in Bangladesh: A Multi-Criteria Decision Analysis using Python},
  year   = {2026},
  note   = {Manuscript in preparation}
}
```

A machine-readable `CITATION.cff` is provided.

## Author

**Naimul Islam**
Civil Engineer · Water Resources & WASH · Climate-Resilient Infrastructure Research
Dhaka, Bangladesh
[LinkedIn](https://linkedin.com/in/naimul-islam-bd) · naimul.islam.bangladesh@gmail.com

## License

Code released under the [MIT License](LICENSE). Data layers retain their original licenses (see table above).

## Acknowledgments

Data providers — GADM, SPARSSO, NOAA, OpenStreetMap contributors, and Global Solar Atlas — are gratefully acknowledged.
