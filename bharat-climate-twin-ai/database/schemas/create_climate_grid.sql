-- =========================================================================
-- Bharat Climate Twin AI - PostGIS / Standard SQL Database Ingestion DDL
-- Table: climate_grid
-- EPSG CRS: 4326 (WGS 84 lat/lon coordinate space)
-- =========================================================================

-- Create the base table structure (fully compatible with standard SQL and PostGIS)
CREATE TABLE IF NOT EXISTS public.climate_grid (
    id SERIAL PRIMARY KEY,
    grid_id VARCHAR(50) NOT NULL,
    date DATE NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    rainfall DOUBLE PRECISION,
    max_temperature DOUBLE PRECISION,
    min_temperature DOUBLE PRECISION,
    temperature_range DOUBLE PRECISION,
    risk_score DOUBLE PRECISION DEFAULT 0.0,
    geom_wkt TEXT, -- Stores WKT format (SRID=4326;POINT(lon lat)) for standard SQL compatibility
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_grid_date UNIQUE (grid_id, date)
);

-- Create primary indices for temporal and grid-specific lookups
CREATE INDEX IF NOT EXISTS idx_climate_grid_lookup ON public.climate_grid (grid_id, date DESC);
CREATE INDEX IF NOT EXISTS idx_climate_grid_date ON public.climate_grid (date);

COMMENT ON TABLE public.climate_grid IS 'Spatial-temporal climate grid cells daily observations table.';
COMMENT ON COLUMN public.climate_grid.grid_id IS 'Unique coordinate-aligned grid cell identifier.';
COMMENT ON COLUMN public.climate_grid.geom_wkt IS 'EWKT representation of coordinates.';
