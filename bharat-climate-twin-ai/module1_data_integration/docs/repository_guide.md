# Phase 1.5 National Climate Repository Guide

## Spatial Persistence Architecture

```
[Climate Master Dataset]
            │
            ▼
+-------------------------------------------------------------+
| NationalClimateRepositoryManager                            |
|  - PostgreSQL 16 + PostGIS 3.4 Spatial Database Storage     |
|  - Ingests Observations into climate_observation table       |
|  - Creates GiST Spatial Index on geom Geometry(Point, 4326) |
|  - Registers Dataset Versions & Lineage Trackers            |
+-------------------------------------------------------------+
            │
            ▼
+-------------------------------------------------------------+
| NationalClimateRepositoryService (Internal Query API)       |
|  - get_observation(observation_id)                          |
|  - get_region(min_lat, max_lat, min_lon, max_lon)            |
|  - get_date(date_str)                                       |
|  - get_dataset(dataset_id)                                  |
|  - get_latest_observations(limit)                           |
+-------------------------------------------------------------+
```

## PostGIS DDL Indexes
```sql
CREATE INDEX idx_obs_geom ON climate_observation USING GIST (geom);
CREATE INDEX idx_obs_date ON climate_observation (observation_date);
```
