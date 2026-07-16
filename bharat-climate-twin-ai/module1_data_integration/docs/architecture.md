# Phase 1.1 Architecture & Control Room Specifications

## Architectural Flow

```
+-------------------------------------------------------------+
| National Climate Data Source Manager (Phase 1.1)            |
|                                                             |
|  +-----------------------+     +-------------------------+  |
|  | NationalSourceRegistry| <-> | SourceMetadata Catalog  |  |
|  +-----------------------+     +-------------------------+  |
|              |                             |                |
|              v                             v                |
|  +-----------------------+     +-------------------------+  |
|  | SourceHealthMonitor   |     | SourceValidator         |  |
|  +-----------------------+     +-------------------------+  |
+-------------------------------------------------------------+
              | (REST Telemetry Feed)
              v
+-------------------------------------------------------------+
| Space-Grade Control Room Dashboard (React + TypeScript)      |
|  - SourceCard Components (IMD, INSAT, MOSDAC, Bhuvan)       |
|  - ConnectionIndicator & SourceStatus Badges                |
|  - CoverageMap & Integration Activity Timeline             |
+-------------------------------------------------------------+
```

## National Data Sources Governance Matrix

| Source Key | Official Agency / Program | Dataset Type | Spatial Resolution | Operational Status |
| :--- | :--- | :--- | :--- | :--- |
| **IMD** | India Meteorological Department | Gridded Rainfall & Temperature | 0.25° x 0.25° Mesh Grid | `CONNECTED` (🟢) |
| **INSAT** | INSAT-3D/3DR Satellites | Multi-Spectral Infrared Telemetry | 1 km Thermal / 4 km IR | `CONNECTED` (🟢) |
| **MOSDAC** | ISRO Data Archival Centre | SST & SCATSAT Ocean Winds | 0.1° Oceanic Grid | `WAITING` (🟡) |
| **Bhuvan** | ISRO Bhuvan Geo-Platform | LULC & Soil Vector Geometries | 30m Raster / Vector | `NOT_CONFIGURED` (⚪) |
| **NICES** | NRSC Climate System | Essential Climate Variables | Variable Spatial Products | `FUTURE_INTEGRATION` (⚪) |
