# Data

Raw GIS layers are not tracked in git. Run `python scripts/download_data.py` from the repository root. It downloads the layers that have stable URLs and prints instructions for the rest.

| File | Source | How obtained | License |
|---|---|---|---|
| `gadm41_BGD.gpkg` | GADM v4.1 | Automatic download | Free for academic and non-commercial use |
| OSM roads (`gis_osm_roads_free_1.shp`) | OpenStreetMap via Geofabrik | Automatic download and unzip | ODbL 1.0 |
| `bgd_nhr_floods_sparsso.shp` | SPARSSO Bangladesh, via HDX (data.humdata.org) | Manual download | Open data |
| `Buffers_ts.shp` (cyclone track buffers) | IBTrACS, NOAA NCEI | Manual; buffer method in `docs/cyclone_buffer_methodology.md` | Open data |
| `PVOUT.tif` (kWh/kWp/day) | Global Solar Atlas | Manual download | CC BY 4.0 |

Expected file names and paths are set in `src/config.py` (`DEFAULT_FILES`).
