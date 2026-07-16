# PostGIS Integration & National-Scale Deployment Architecture

This document covers the architectural layout, database models, spatial query optimizations, and scaling strategies for the **PostgreSQL + PostGIS database integration** in **Phase 2A - Step 7**.

---

## 1. System Architecture

The database layer serves as the persistent spatial-temporal storage for gridded climatological indicators, supplying data to the Uvicorn/FastAPI backend server and simulation engines.

```mermaid
graph LR
    A[Raw Ingestion / Satellites] --> B[Geospatial Grid Engine]
    B --> C[ClimateGridInsertionService]
    C --> D[(PostgreSQL / PostGIS Database)]
    D --> E[ClimateGridQueryService]
    E --> F[FastAPI Web REST APIs]
    E --> G[AI Downscaling / Risk Engines]
```

---

## 2. Dynamic PostGIS-Missing Fallback Protocol

A core feature of the database layer is its **resilience and portability**. Because PostGIS extensions may not be installed on all standard or managed local environments, the schema migration and query services feature an automatic fallback check:

```mermaid
flowchart TD
    A[Start Migrations] --> B{PostGIS Installed?}
    B -- Yes --> C[Create Base Table + geometry Column + Spatial GIST Index]
    B -- No --> D[Create Base Table with geom_wkt TEXT column and standard indices]
    C --> E[Query Service detects PostGIS]
    D --> F[Query Service detects standard SQL]
    E --> G[Radius queries use PostGIS ST_DWithin]
    F --> H[Radius queries use Bounding Box SQL + Python Haversine filters]
```

### Proximity Query Compatibility:
* **PostGIS Mode**: Uses `ST_DWithin(geom::geography, ST_MakePoint(lon, lat)::geography, radius_meters)` which processes distance queries directly on WGS84 geodesic coordinates.
* **Standard SQL Fallback Mode**:
  1. Computes coordinate offsets based on Earth's ellipsoidal curvature to construct a rough bounding box.
  2. Queries the database using standard B-Tree indexes: `latitude BETWEEN min_lat AND max_lat AND longitude BETWEEN min_lon AND max_lon`.
  3. Uses the **Haversine Formula** in Python to calculate precise geodesic distances on candidates and filters out outliers.

---

## 3. Preparing for National-Scale Deployment

When deploying at a national scale (covering all of India at 0.25° grid resolution with multiple daily indicators), the database grows by **over 1.5 million rows per year**. To maintain fast spatial search times, we implement the following database design practices:

### A. Declarative Range Table Partitioning
Rather than storing all history in a single table, the `climate_grid` table is partitioned by Year. This ensures that queries requesting recent ranges only scan partitions matching those dates.

#### SQL DDL for Partitioning:
```sql
-- Create Partitioned Master Table (Note: Primary keys must include the partitioning column)
CREATE TABLE public.climate_grid_partitioned (
    id SERIAL,
    grid_id VARCHAR(50) NOT NULL,
    date DATE NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    rainfall DOUBLE PRECISION,
    max_temperature DOUBLE PRECISION,
    min_temperature DOUBLE PRECISION,
    temperature_range DOUBLE PRECISION,
    risk_score DOUBLE PRECISION,
    geom_wkt TEXT,
    geom geometry(Point, 4326),
    PRIMARY KEY (grid_id, date)
) PARTITION BY RANGE (date);

-- Create yearly partitions
CREATE TABLE climate_grid_y2025 PARTITION OF climate_grid_partitioned
    FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');

CREATE TABLE climate_grid_y2026 PARTITION OF climate_grid_partitioned
    FOR VALUES FROM ('2026-01-01') TO ('2027-01-01');
```

### B. High-Performance Spatial Indexing
A **GIST (Generalized Search Tree)** index is created on the `geom` column to speed up geometric operations:
```sql
CREATE INDEX idx_climate_grid_geom ON climate_grid USING GIST (geom);
```
GIST indexes segment the coordinate space into hierarchically structured bounding envelopes, reducing geometric search query complexities from $O(N)$ to $O(\log N)$.

### C. Thread-Safe Connection Pooling
Managed by [PostgreSQLConnector](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/database/connector.py) using `psycopg2.pool.ThreadedConnectionPool`. This maintains a pool of persistent connections, avoiding TCP socket handshake overhead for each query.

---

## 4. API Reference

### 1. Ingestion / Data Insertion
```python
from database.services.insertion_service import ClimateGridInsertionService
inserter = ClimateGridInsertionService()
inserter.insert_grid_records(dataframe)
```

### 2. Radius Spatial Query
```python
from database.services.query_service import ClimateGridQueryService
query_service = ClimateGridQueryService()

# Find all grid points within 50km of Madurai (9.92, 78.12)
df = query_service.get_within_radius(lat=9.92, lon=78.12, radius_km=50.0, date="2026-06-05")
```
