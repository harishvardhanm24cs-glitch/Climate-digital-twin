-- =========================================================================
-- Bharat Climate Twin AI - PostGIS Database Ingestion Schema
-- Region: Tamil Nadu Spatial Grid Climate Data
-- EPSG Spatial Reference System: 4326 (WGS 84 Lat/Lon)
-- =========================================================================

-- Enable PostGIS extension if it does not already exist
CREATE EXTENSION IF NOT EXISTS postgis;

-- 1. Create Ingestion Staging Table (matches CSV format exactly)
CREATE TABLE IF NOT EXISTS staging_tamil_nadu_climate (
    grid_id VARCHAR(50),
    date DATE,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    rainfall DOUBLE PRECISION,
    max_temperature DOUBLE PRECISION,
    min_temperature DOUBLE PRECISION,
    temperature_range DOUBLE PRECISION,
    geom_wkt TEXT
);

-- 2. Create Production Spatial-Temporal Table
CREATE TABLE IF NOT EXISTS public.tamil_nadu_climate_grid (
    id SERIAL PRIMARY KEY,
    grid_id VARCHAR(50) NOT NULL,
    date DATE NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    rainfall DOUBLE PRECISION,
    max_temperature DOUBLE PRECISION,
    min_temperature DOUBLE PRECISION,
    temperature_range DOUBLE PRECISION,
    geom geometry(Point, 4326),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_grid_cell_date UNIQUE (grid_id, date)
);

-- 3. Create Spatial and Temporal Indices
CREATE INDEX IF NOT EXISTS idx_tn_climate_grid_geom 
    ON public.tamil_nadu_climate_grid USING GIST (geom);

CREATE INDEX IF NOT EXISTS idx_tn_climate_grid_id_date 
    ON public.tamil_nadu_climate_grid (grid_id, date DESC);

COMMENT ON TABLE public.tamil_nadu_climate_grid IS 'Tamil Nadu discretized spatial climate grid observations.';
COMMENT ON COLUMN public.tamil_nadu_climate_grid.grid_id IS 'Unique coordinate-aligned grid cell identifier.';
COMMENT ON COLUMN public.tamil_nadu_climate_grid.geom IS 'Spatial POINT geometry reference (SRID 4326).';

-- =========================================================================
-- Data Load Pipeline Steps (Reference Script)
-- =========================================================================

-- Step A: Clear staging area
-- TRUNCATE TABLE staging_tamil_nadu_climate;

-- Step B: Bulk copy from exported CSV file
-- Run command inside PostgreSQL shell or pgAdmin:
-- \copy staging_tamil_nadu_climate(grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, temperature_range, geom_wkt) FROM '/path/to/tamil_nadu_climate_grid.csv' DELIMITER ',' CSV HEADER;

-- Step C: Upsert from Staging into Production (Populating the geometry using PostGIS conversion)
-- INSERT INTO public.tamil_nadu_climate_grid (
--     grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, temperature_range, geom
-- )
-- SELECT 
--     grid_id, 
--     date, 
--     latitude, 
--     longitude, 
--     rainfall, 
--     max_temperature, 
--     min_temperature, 
--     temperature_range,
--     ST_GeomFromEWKT(geom_wkt) AS geom
-- FROM staging_tamil_nadu_climate
-- ON CONFLICT (grid_id, date) 
-- DO UPDATE SET 
--     rainfall = EXCLUDED.rainfall,
--     max_temperature = EXCLUDED.max_temperature,
--     min_temperature = EXCLUDED.min_temperature,
--     temperature_range = EXCLUDED.temperature_range,
--     geom = EXCLUDED.geom;
