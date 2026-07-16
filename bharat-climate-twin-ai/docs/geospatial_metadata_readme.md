# Geospatial Climate Grid Engine Metadata & Integration Documentation

This document describes the design, coordinate system, and database loading specifications for the **Geospatial Climate Grid Engine** implemented in **Phase 2A - Step 6**.

---

## 1. Spatial-Temporal Grid Design

To enable regional digital twin simulations, microclimate models, and SQL spatial queries, point observations are projected onto coordinate-aligned geographic grid cells.

### Grid Characteristics:
* **Spatial Reference System**: WGS 84 (2D Geographic Lat/Lon, EPSG:4326).
* **Grid Spacing Resolution**: Configured at 0.25° (approximately 27.5 km in UTM Zone 44N).
* **Target Geographic Bounds (Tamil Nadu)**:
  * Latitude: $8.0^\circ\text{ N}$ to $13.6^\circ\text{ N}$
  * Longitude: $76.25^\circ\text{ E}$ to $80.35^\circ\text{ E}$
* **Grid Cell Centroids**: Coordinate points are rounded to the nearest resolution increment (e.g. 10.12° N rounds to 10.00° or 10.25° centroid grid points depending on resolution boundary).

---

## 2. Unique Grid Cell ID Schema

To prevent decimal truncation and floating-point comparison precision bugs (where float representation varies slightly across databases and runtimes), grid identifiers are generated using scaled integer coordinate boundaries:
$$\text{Grid ID} = \text{"IN\_TN\_G\_"} + \text{ScaledLatitude} + \text{"\_"} + \text{ScaledLongitude}$$
Where:
* $\text{ScaledLatitude} = \text{int}(\text{round}(\text{CentroidLatitude} \times 100))$
* $\text{ScaledLongitude} = \text{int}(\text{round}(\text{CentroidLongitude} \times 100))$

*Example*: Centroid Coordinate $(13.00, 80.25)$ scales to `IN_TN_G_1300_8025`.

---

## 3. Data Dictionary: `tamil_nadu_climate_grid.csv`

| Column Name | Data Type | Database Mapping | Description |
| :--- | :--- | :--- | :--- |
| `grid_id` | String | `VARCHAR(50)` | Unique coordinates-aligned grid cell identifier. |
| `date` | String (YYYY-MM-DD) | `DATE` | ISO 8601 observation date. |
| `latitude` | Float | `DOUBLE PRECISION` | Centroid latitude coordinate (EPSG:4326). |
| `longitude` | Float | `DOUBLE PRECISION` | Centroid longitude coordinate (EPSG:4326). |
| `rainfall` | Float | `DOUBLE PRECISION` | Average precipitation recorded inside the cell bounds (mm). |
| `max_temperature`| Float | `DOUBLE PRECISION` | Average maximum daily temperature inside the cell bounds (°C). |
| `min_temperature`| Float | `DOUBLE PRECISION` | Average minimum daily temperature inside the cell bounds (°C). |
| `temperature_range`| Float | `DOUBLE PRECISION` | Daily Temperature Range ($T_{\text{max}} - T_{\text{min}}$) (°C). |
| `geom_wkt` | String | `TEXT` | PostGIS Extended WKT format: `SRID=4326;POINT(lon lat)`. |

---

## 4. PostGIS Database Ingestion Guide

A SQL schema and COPY script is provided at [tamil_nadu_postgis.sql](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/database/schemas/tamil_nadu_postgis.sql).

### Step 1: Create Staging and Production Tables
Run the DDL schema to enable spatial indexes and create tables:
```bash
psql -d bharat_climate_db -f database/schemas/tamil_nadu_postgis.sql
```

### Step 2: Copy Spatial CSV into Database Staging Table
```sql
\copy staging_tamil_nadu_climate(grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, temperature_range, geom_wkt) FROM 'data/processed/tamil_nadu_climate_grid.csv' DELIMITER ',' CSV HEADER;
```

### Step 3: Populate Geometry Column in Production
Use PostGIS geometry mapping with standard spatial point parsing:
```sql
INSERT INTO public.tamil_nadu_climate_grid (
    grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, temperature_range, geom
)
SELECT 
    grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, temperature_range,
    ST_GeomFromEWKT(geom_wkt) AS geom
FROM staging_tamil_nadu_climate;
```

---

## 5. Extensions & Future Satellite Integrations

The engine features modular, reusable parser interfaces (`GriddedRasterParser`) designed for parsing satellite imagery products:

```mermaid
classDiagram
    class GriddedRasterParser {
        <<interface>>
        +load_gridded_data(file_path, parameter_name) DataFrame
    }
    class INSATHDF5Parser {
        +load_gridded_data(file_path, parameter_name) DataFrame
    }
    class MOSDACNetCDFParser {
        +load_gridded_data(file_path, parameter_name) DataFrame
    }
    class BhuvanWMSParser {
        +load_gridded_data(file_path, parameter_name) DataFrame
    }
    
    GriddedRasterParser <|-- INSATHDF5Parser
    GriddedRasterParser <|-- MOSDACNetCDFParser
    GriddedRasterParser <|-- BhuvanWMSParser
```

1. **INSAT (HDF5)**: Uses the `INSATHDF5Parser` implementation to read land surface temperature or precipitation estimates from INSAT-3D/3DR payloads, mapping dimensions from local sensor scan angles.
2. **MOSDAC (NetCDF)**: Reads spatial data models using netCDF4 libraries, aligning coordinate arrays directly with the 0.25° grid boundaries.
3. **Bhuvan (WMS)**: Fetches geo-registered vector tile files or web map services via Web Map Service (WMS) capabilities, interpolating coordinate attributes natively into grid cell attributes.
