# Phase 1.4 Climate Dataset Harmonization Guide

## Unification Architecture

```
[Heterogeneous Acquired Datasets]
  - IMD Daily Rainfall Grids (.nc)
  - IMD Max Temperature Grids (.grd)
  - IMD Min Temperature Grids (.grd)
            │
            ▼
+-------------------------------------------------------------+
| ClimateDatasetHarmonizerEngine                              |
|  - Standardizes Field Names & Variables                     |
|  - Standardizes Units (mm/day, °C)                          |
|  - Standardizes Coordinates (WGS84 EPSG:4326 Mesh Grid)     |
|  - Standardizes ISO Timestamps (YYYY-MM-DD)                 |
+-------------------------------------------------------------+
            │
            ▼
+-------------------------------------------------------------+
| Climate Master Dataset Deliverables                         |
|  - climate_master.parquet & climate_master.csv              |
|  - JSON Reports (harmonization_report.json, schema.json)    |
+-------------------------------------------------------------+
```

## Canonical Schema Definition
- `observation_id`: Unique grid observation key.
- `observation_date`: ISO 8601 Date.
- `latitude`, `longitude`: WGS84 coordinates.
- `rainfall_mm`: Precipitation in mm/day.
- `max_temperature_c`, `min_temperature_c`: Temperatures in °C.
