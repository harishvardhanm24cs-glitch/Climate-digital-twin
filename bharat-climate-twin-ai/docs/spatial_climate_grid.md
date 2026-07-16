# Module 2 – Phase 2.2: Spatial Climate Grid Documentation

## Overview

The **Spatial Climate Grid** assigns a virtual spatial geometry to every climate observation,
transforming the Digital Twin from a data table into a living spatial representation of Tamil Nadu.

## Grid Mesh Design

| Property | Value |
|:---|:---|
| Coordinate System | WGS84 EPSG:4326 |
| Resolution | 0.25° × 0.25° |
| Coverage | Tamil Nadu (Lat 8°–13.5°N, Lon 76°–80.5°E) |
| Total Cells | ~437 grid cells |
| Geometry Type | Geometry(Point, 4326) + Polygon boundaries |

## GeoJSON Schema (Point Feature)

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [80.27, 13.08] },
  "properties": {
    "grid_id": "TN_1308_8027",
    "rainfall_mm": 21.4,
    "max_temperature_c": 34.2,
    "min_temperature_c": 25.0,
    "status": "CURRENT",
    "fill_color": "#27AE60"
  }
}
```

## Module Architecture

| Module | Responsibility |
|:---|:---|
| `grid_repository.py` | `GridCell` registry with coordinate lookups |
| `spatial_index.py` | Bounding box queries & nearest cell resolver |
| `geojson_generator.py` | Point & Polygon GeoJSON FeatureCollection exporter |
| `grid_manager.py` | Pipeline orchestrator & standalone demo |

## Outputs

| File | Description |
|:---|:---|
| `spatial_grid.geojson` | Leaflet-ready polygon FeatureCollection |
| `reports/grid_metadata.json` | Coverage stats & bounding box |
