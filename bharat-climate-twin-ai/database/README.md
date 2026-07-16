# 🗄️ Bharat Climate Twin AI — Database Service

The database layer utilizes **PostgreSQL** with the **PostGIS** extension to enable spatial queries, grid indexing, and weather station point lookups.

---

## 📂 Directory Layout

Database files are structured as follows:

```
database/
├── schemas/               # Raw SQL schemas, PostGIS extensions setup, and database index definitions
├── migrations/            # Alembic migration versions and config files
└── seed-data/             # JSON/CSV seed files and Python DB seeding automation scripts
```

---

## 🗺️ Spatial Schema Design

The climate digital twin stores spatial telemetry grids using PostGIS geometries:

### 1. `weather_stations`
Stores metadata and coordinate points of all active meteorological observation stations:
```sql
CREATE TABLE weather_stations (
    id SERIAL PRIMARY KEY,
    station_code VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    location GEOGRAPHY(Point, 4326) NOT NULL,  -- Latitude & Longitude using standard WGS84
    elevation_meters NUMERIC(6, 2)
);
```

### 2. `imd_grid_cells`
Predefined geographic polygons matching IMD's gridded resolution (e.g. 0.25° x 0.25° grid squares):
```sql
CREATE TABLE imd_grid_cells (
    id SERIAL PRIMARY KEY,
    grid_x INTEGER NOT NULL,                   -- X index on IMD mesh
    grid_y INTEGER NOT NULL,                   -- Y index on IMD mesh
    boundary GEOMETRY(Polygon, 4326) NOT NULL  -- Coordinates defining the square cell
);
CREATE INDEX idx_grid_boundary ON imd_grid_cells USING GIST (boundary);
```

### 3. `daily_telemetry`
Linked observations mapping back to grid cells and stations for each date:
```sql
CREATE TABLE daily_telemetry (
    id BIGSERIAL PRIMARY KEY,
    grid_cell_id INTEGER REFERENCES imd_grid_cells(id),
    station_id INTEGER REFERENCES weather_stations(id),
    observation_date DATE NOT NULL,
    precipitation_mm NUMERIC(5, 2),
    temp_max_celsius NUMERIC(4, 2),
    temp_min_celsius NUMERIC(4, 2),
    humidity_percentage INTEGER,
    UNIQUE (grid_cell_id, station_id, observation_date)
);
```

---

## ⚡ Running Migrations

Database structures are managed using **Alembic** under the FastAPI settings context.
To generate a new database version:
```bash
alembic revision --autogenerate -m "Add PostGIS tables"
```
To run outstanding migrations against the database:
```bash
alembic upgrade head
```
