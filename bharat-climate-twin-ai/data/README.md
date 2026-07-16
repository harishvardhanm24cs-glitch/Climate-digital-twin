# 💾 Bharat Climate Twin AI — Data Directory

The `data/` directory acts as the centralized data store for weather stations, satellite feeds, and gridded coordinates. Due to file size limitations, datasets should be git-ignored; only pipelines and sample configurations are committed.

---

## 📂 Directory Layout

```
data/
├── raw/                  # Compressed, untouched files immediately after download
├── processed/            # Intersected NetCDF/geopandas files ready for model training
├── external/             # Static reference geographic datasets (India district shapes, topography)
├── imd/                  # India Meteorological Department specific gridded subfolders (raw/processed)
└── insat/                # ISRO INSAT satellite frames (HDF5 raw bands, mapped image tiles)
```

---

## 🗺️ Climate Ingestion Datasets

The simulation utilizes two primary datasets:

### 1. IMD Gridded Datasets
*   **Rainfall**: Daily grids of `0.25° x 0.25°` resolution.
*   **Temperature**: Daily grids of `0.5° x 0.5°` (minimum/maximum/average temperature anomaly).
*   **Format**: Extracted binary `.GRD` formats or NetCDF `.nc` arrays.

### 2. INSAT Satellite Telemetry
*   **Source**: INSAT-3D and INSAT-3DR geostationary meteorological payloads.
*   **Data Channels**: Imager bands (Visible, Shortwave IR, Middle IR, Water Vapor, Thermal IR1, Thermal IR2) + atmospheric sounder vertical profiles (19 bands).
*   **Format**: Distributed as hierarchical data files (`.h5` / HDF5 files).

---

## ⚙️ Data Ingestion Pipeline

To process incoming telemetry:
1.  **Extract**: Download daily IMD records and satellite passes.
2.  **Align**: Interpolate IMD grids and INSAT projections onto a standardized bounding box covering the Indian Landmass `[6.0°N to 38.0°N]` and `[68.0°E to 98.0°E]`.
3.  **Serialize**: Write the aligned arrays into `.nc` NetCDF4 files in `data/processed/` for instant ingestion by the AI Engine training loop.
