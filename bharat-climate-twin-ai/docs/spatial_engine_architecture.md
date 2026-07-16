# Geospatial Twin Engine Architecture (Phase 2B.4)

The Geospatial Twin Engine converts tabular climate grid state snapshots into spatial Digital Twin objects and exports GIS layers (GeoJSON, Map Tiles, Spatial Metadata, and District Layers) formatted for Leaflet web mapping applications.

```mermaid
graph TD
    subgraph State Engine
        SM[StateManager]
        SR[StateRepository]
        SN[StateSnapshots]
        SM --> SN
    end

    subgraph Geospatial Twin Engine
        GE[GeospatialTwinEngine]
        SO[SpatialTwinObject]
        GE --> SO
    end

    subgraph Leaflet Ready Exports
        GJ[GeoJSON FeatureCollection]
        TL[Slippy Map Tiles PNG]
        MD[Spatial Metadata JSON]
        DL[District Layers Polygon GeoJSON]
        GE --> GJ
        GE --> TL
        GE --> MD
        GE --> DL
    end

    SN --> GE
    SR --> GE
```

---

## GIS Implementations

### 1. Spatial Twin Object
A `SpatialTwinObject` binds a meteorological `StateSnapshot` with its coordinates (`latitude`, `longitude`) and PostGIS geometry WKT from the database. It exposes:
- `to_geojson_feature()`: Returns a Leaflet-ready GeoJSON feature:
  ```json
  {
      "type": "Feature",
      "geometry": { "type": "Point", "coordinates": [longitude, latitude] },
      "properties": {
          "grid_id": "...",
          "rainfall": ...,
          "max_temperature": ...,
          "min_temperature": ...,
          "risk_score": ...,
          "status": "...",
          "version": ...,
          "last_updated": "..."
      }
  }
  ```

### 2. Slippy Map Tile Renderer
`GeospatialTwinEngine` generates standard slippy tiles (`z/x/y.png`) dynamically using Pillow:
- **Bounds calculation**: Translates Slippy Map tile coordinates `(x, y, zoom)` into EPSG:4326 bounding boxes `(min_lon, min_lat, max_lon, max_lat)`:
  $$\text{lon} = \frac{x}{2^{\text{zoom}}} \times 360 - 180$$
  $$\text{lat} = \frac{180}{\pi} \arctan\left(\sinh\left(\pi - \frac{2\pi y}{2^{\text{zoom}}}\right)\right)$$
- **Pixel projection**: Translates grid coordinates `(lat, lon)` into tile pixel positions `(px, py)` on a standard `256x256` canvas:
  $$x_{\text{pixel}} = \frac{\text{lon} + 180}{360} \times 2^{\text{zoom}} \times 256$$
  $$y_{\text{pixel}} = \left(1 - \frac{\ln\left(\tan(\text{lat}_{\text{rad}}) + \sec(\text{lat}_{\text{rad}})\right)}{\pi}\right) \times 2^{\text{zoom}-1} \times 256$$
- **Drawing**: Plots intersecting grid cells on a transparent RGBA PNG canvas, color-coding markers by status:
  - `CRITICAL` $\rightarrow$ Red `(231, 76, 60, 255)`
  - `WARNING` $\rightarrow$ Orange `(230, 126, 34, 255)`
  - `NORMAL` $\rightarrow$ Green `(46, 204, 113, 255)`

### 3. Spatial Metadata & Bounding Boxes
- `get_spatial_metadata(date_val)`: Extracts boundary limits, calculates geographical grid centers, and resolves zoom configs.

### 4. District Polygon Aggregation Layer
To support aggregated administrative visualizations, `GeospatialTwinEngine` groups active grid points into district boundary polygons using:
- **WKT Polygon Parser**: Parses WKT `POLYGON` strings from `SpatialRegions` into coordinate vertex lists.
- **Ray-Casting Containment**: Evaluates coordinate containment inside district boundaries without external Shapely/GDAL dependencies:
  ```python
  def point_in_polygon(lat, lon, poly):
      # Returns True if point falls inside polygon boundary vertices
  ```
- **Property Aggregation**: Computes average temperatures, total rainfall, average risk scores, and the highest status severity (e.g. if any cell is critical, the district status is critical) across all grids inside each district, returning a Leaflet polygon GeoJSON collection.
