# Cyclone Storm-Track Buffer — Derivation Methodology

The `Buffers_ts.shp` file is **derived data** — it does not come pre-packaged. This document describes how it was generated from the raw IBTrACS archive so that the analysis can be reproduced.

## Raw input

- **Dataset:** IBTrACS v04r00 — *International Best Track Archive for Climate Stewardship*
- **Source:** [https://www.ncei.noaa.gov/products/international-best-track-archive](https://www.ncei.noaa.gov/products/international-best-track-archive)
- **Basin filter:** North Indian Ocean (NI)
- **License:** Public domain

The CSV / shapefile distribution from NCEI provides per-cyclone time-stamped track points with attributes including position (`LAT`, `LON`), wind speed, and storm name.

## Procedure

1. **Filter to Bangladesh-affecting events.** Retain tracks whose minimum distance to the Bangladesh coastline is below a threshold (default: 300 km) OR which made landfall in Bangladesh. The headline events covered are Sidr (2007), Aila (2009), Mahasen (2013), Roanu (2016), Mora (2017), Fani (2019), Bulbul (2019), Amphan (2020), Yaas (2021), Sitrang (2022), Mocha (2023), and Remal (2024).
2. **Convert points to lines.** For each storm, sort track points chronologically and connect successive points into a `LineString` (one line per storm).
3. **Reproject to a metric CRS.** Convert all storm tracks to `EPSG:3106` (Bangladesh Transverse Mercator) so that buffer distances can be expressed in metres.
4. **Buffer each track.** Apply a fixed hazard-radius buffer to each storm-track line. A default of **50 km** is used in the published manuscript — this approximates the radius of damaging-wind / surge influence for Bay of Bengal cyclones at landfall.
5. **Dissolve.** Union all per-storm buffers into a single multi-polygon. This is the cyclone hazard envelope used for the MCDA exclusion step.
6. **Export.** Save as `Buffers_ts.shp` (ESRI Shapefile, with companion `.dbf`, `.shx`, `.prj`).

## Sensitivity considerations

The buffer radius is the single most influential parameter in this derivation. A robustness check using radii of 30 km, 50 km, and 75 km is recommended for sensitivity analysis in the manuscript — wider buffers obviously shrink the candidate-site pool, particularly along the southwestern coast.

## Re-deriving the layer

The buffering step is intentionally kept out of the main pipeline because (a) IBTrACS is regularly updated as new storms are tracked, and (b) the choice of buffer radius is a methodological decision the user should make explicitly. A standalone helper script will be added in a future release; for now the procedure is documented above for transparency.
