# Bharat Climate Twin AI - Database Architecture & Design

This document details the design, workflows, spatial implementation, and scalability plan of the Climate Persistence Layer for the AI-Powered Digital Twin of India's Climate.

---

## 1. Database Design & Entity Relationships

The persistence layer is structured under a dedicated PostgreSQL schema `climate` to maintain modular separation from other services.

### Entity Relationship Diagram (Conceptual)
```mermaid
erDiagram
    CLIMATE_GRID {
        int id PK
        varchar grid_id
        date observation_date
        float latitude
        float longitude
        float rainfall
        float max_temperature
        float min_temperature
        float temperature_range
        float rainfall_7day_avg
        float rainfall_30day_avg
        float temperature_7day_avg
        float temperature_30day_avg
        boolean heatwave_indicator
        boolean drought_indicator
        float risk_score
        geometry geom
        timestamp created_at
        timestamp updated_at
    }
    DATASET_METADATA {
        int id PK
        varchar dataset_name
        varchar source
        varchar resolution
        varchar coordinate_system
        timestamp import_time
        int record_count
    }
    PIPELINE_EXECUTION {
        int id PK
        timestamp execution_time
        int records_processed
        int records_inserted
        varchar status
        text errors
    }
    SPATIAL_REGIONS {
        int id PK
        varchar district
        varchar state
        int grid_count
        geometry bounding_box
    }
```

*   **`climate.climate_grid`**: The central spatial-temporal table storing weather observations and computed anomalies/features.
*   **`climate.dataset_metadata`**: Stores lineage records of raw/processed source files.
*   **`climate.pipeline_execution`**: Monitors ETL workflow executions and records processed/inserted.
*   **`climate.spatial_regions`**: Contains administrative boundaries (districts/states) for spatial slicing.

---

## 2. Spatial & PostGIS Design

To support spatial-temporal queries, the database relies on the PostGIS extension.

*   **Coordinate Reference System (CRS)**: EPSG:4326 (WGS 84 coordinate space).
*   **Geometry Column**: The `geom` field in `climate_grid` stores `geometry(Point, 4326)` representing the cell centroid.
*   **Spatial Indexing**: A GiST (Generalized Search Tree) index is created on the `geom` column:
    ```sql
    CREATE INDEX idx_climate_grid_geom ON climate.climate_grid USING GIST (geom);
    ```
    This enables indexing multidimensional bounding geometries for geographic distance lookups.

---

## 3. High-Performance Ingestion Workflow

To scale to nationwide climate datasets (~25.8M rows), a chunked `COPY FROM` streaming pipeline is implemented.

```mermaid
flowchart TD
    A[Start Import] --> B[Read CSV in Chunks]
    B --> C[Compute Temperature Range & Derived Features]
    C --> D[Run ClimateFeatureEngine for rolling averages]
    D --> E[Generate WKT Geometry Strings]
    E --> F[Serialize Chunk to tab-delimited StringIO]
    F --> G[Run COPY FROM STDIN inside transaction]
    G --> H{More Chunks?}
    H -- Yes --> B
    H -- No --> I[Commit Transaction]
    I --> J[End Import]
```

*   **StringIO streaming**: Converts the pandas DataFrame chunks directly into memory buffers, avoiding file-write overhead.
*   **COPY Command**: Inserts data directly into the table, bypassing individual INSERT parsing.
*   **Transaction Isolation**: The ingestion is wrapped in database transactions to roll back on error.

---

## 4. Repository Pattern & Spatial Query Layer

The **Repository Pattern** decouples database interaction code from the core Digital Twin business logic.
*   **`ClimateGridRepository`**: Contains clean methods for temporal lookups (`get_grid_by_id`, `get_state_by_date`) and basic metrics history.
*   **`ClimateQueryService`**: Leverages PostGIS functions to provide advanced spatial-temporal searches:
    *   *Nearby Proximity*: Uses `ST_DistanceSphere` to query grids within a radius.
    *   *Bounding Box*: Uses `ST_MakeEnvelope` and `ST_Contains` for region lookups.
    *   *District Intersection*: Performs spatial join intersections (`ST_Contains`) between district polygon boundaries and grid points.

---

## 5. Future Nationwide Scaling

*   **Table Partitioning**: Implement declarative table partitioning by `observation_date` (e.g. monthly or yearly partitions) to prevent degradation of index performance over time.
*   **Vector Tile Service**: Implement server-side PostGIS MVT generation (`ST_AsMVT`) to stream coordinate points directly to frontend mapping tools.
*   **Parallel Ingestion**: Distribute chunks among parallel workers to ingest multiple years of historical data simultaneously.
