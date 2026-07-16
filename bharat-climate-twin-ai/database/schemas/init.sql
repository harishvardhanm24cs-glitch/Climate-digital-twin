-- Bharat Climate Twin AI DB Initialisation Schema
-- Initialises PostGIS extension, spatial tables, and indexes.

-- 1. Enable PostGIS Extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- 2. Create weather_stations table (Ground station points)
CREATE TABLE IF NOT EXISTS weather_stations (
    id SERIAL PRIMARY KEY,
    station_code VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    state VARCHAR(50) NOT NULL,
    location GEOGRAPHY(Point, 4326) NOT NULL,  -- WGS 84 Coordinates
    elevation_meters NUMERIC(6, 2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index station geography for spatial queries (GIST index)
CREATE INDEX IF NOT EXISTS idx_stations_location 
ON weather_stations USING GIST (location);

-- 3. Create imd_grid_cells table (geographic grid squares)
CREATE TABLE IF NOT EXISTS imd_grid_cells (
    id SERIAL PRIMARY KEY,
    grid_x INTEGER NOT NULL,
    grid_y INTEGER NOT NULL,
    boundary GEOMETRY(Polygon, 4326) NOT NULL, -- 0.25 deg polygon coordinates
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index boundaries using GIST for coordinate intersection queries
CREATE INDEX IF NOT EXISTS idx_grid_boundary 
ON imd_grid_cells USING GIST (boundary);

-- Unique constraint to prevent duplicate coordinates definitions
ALTER TABLE imd_grid_cells ADD CONSTRAINT uq_grid_coord UNIQUE (grid_x, grid_y);

-- 4. Create daily_telemetry table
CREATE TABLE IF NOT EXISTS daily_telemetry (
    id BIGSERIAL PRIMARY KEY,
    grid_cell_id INTEGER REFERENCES imd_grid_cells(id) ON DELETE CASCADE,
    station_id INTEGER REFERENCES weather_stations(id) ON DELETE SET NULL,
    observation_date DATE NOT NULL,
    precipitation_mm NUMERIC(6, 2) CHECK (precipitation_mm >= 0),
    temp_max_celsius NUMERIC(4, 2) CHECK (temp_max_celsius BETWEEN -20 AND 60),
    temp_min_celsius NUMERIC(4, 2) CHECK (temp_min_celsius BETWEEN -20 AND 60),
    relative_humidity INTEGER CHECK (relative_humidity BETWEEN 0 AND 100),
    wind_speed_kmh NUMERIC(5, 2) CHECK (wind_speed_kmh >= 0),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_grid_date UNIQUE (grid_cell_id, observation_date)
);

-- Indexes for lightning-fast date range queries
CREATE INDEX IF NOT EXISTS idx_telemetry_date ON daily_telemetry(observation_date);
CREATE INDEX IF NOT EXISTS idx_telemetry_grid_date ON daily_telemetry(grid_cell_id, observation_date);
