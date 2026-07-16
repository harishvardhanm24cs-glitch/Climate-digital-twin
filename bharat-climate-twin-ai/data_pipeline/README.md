# ⚙️ Bharat Climate Twin AI — Data Pipeline Ingestion Framework

This folder contains the gridded climate data extraction, validation, and ingestion pipeline modules for IMD rainfall and temperature datasets.

---

## 🌎 Ingestion Architecture

The pipeline uses a modular, factory-based architecture conforming to clean architecture and SOLID design principles.

```
data_pipeline/
├── ingestion/
│   ├── loader.py             # Loader Factory (extension router)
│   ├── rainfall_loader.py    # Reads NetCDF datasets using xarray
│   └── temperature_loader.py # Reads flat binary GRD grids using numpy
│
├── validation/
│   └── dataset_validator.py  # Scans corruptions, shapes, ranges, limits
│
├── transformation/
│   └── metadata_extractor.py # Pulls spatial-temporal variables metadata
│
├── monitoring/
│   └── logger.py             # Setup rotating logs under logs/
│
└── pipeline.py               # Central orchestrator pipeline flow
```

---

## 🔄 Pipeline Workflow

When executing `python data_pipeline/pipeline.py`, the ingestion framework goes through the following sequence:

```mermaid
graph TD
    A[Start Pipeline] --> B[Scan raw/ directories]
    B --> C{Files found?}
    C -- Yes --> D[Ingest via LoaderFactory]
    C -- No --> E[Exit with Error]
    D --> F[Load using Rainfall/Temperature Loader]
    F --> G[Extract spatial-temporal attributes]
    G --> H[Run dataset validation checks]
    H --> I[Consolidate validation_report.json]
    I --> J[Serialize dataset_metadata.json]
    J --> K[Pipeline Finished Successfully]
```

1.  **Detect Dataset**: Scans raw data folders (`data/raw/rainfall`, `data/raw/max_temperature`, `data/raw/min_temperature`) mapped in `config.yaml`.
2.  **Load Dataset**: Delegates reading to either `RainfallLoader` (NetCDF) or `TemperatureLoader` (GRD flat binary) via the `LoaderFactory`.
3.  **Extract Metadata**: Pulls coordinate names, sizes, variables, grid bounds, missing counts, and spatial resolution.
4.  **Validate Dataset**: Verifies formats, grid boundaries, typical physical ranges, and file completeness.
5.  **Generate Report**: Consolidates validation status reports to `data_pipeline/validation_report.json` and catalogs metadata profiles in `docs/dataset_metadata.json`.

---

## 🛠️ Loader Design Patterns

### Loader Interface and Factory
Ingest operations are abstracted through loaders. File routing is dynamically resolved at runtime by matching file extensions:
*   **`.nc` / `.nc4` / `.netcdf`** files route to `RainfallLoader` returning an `xarray.Dataset`.
*   **`.grd`** files route to `TemperatureLoader` returning a structured `TemperatureDataset` container holding float32 values of shape `(days, 31, 31)`.

No hardcoded directories are used; all routes are mapped inside `config.yaml`.

---

## 🔮 Future ETL Stages

In the next phase (Phase 2B), the following ETL layers will be implemented:
1.  **Geospatial Alignment & Resampling**: Standardize both temperature (1.0° resolution) and rainfall (0.25° resolution) coordinates onto a uniform 0.25° coordinate grid covering the Indian sub-continent boundaries `[6.0°N to 38.0°N]` and `[68.0°E to 98.0°E]`.
2.  **Imputation & Outlier Cleansing**: Impute missing cells and mask `99.9` temperature sentinel points.
3.  **Database Ingestion**: Seed PostGIS spatial tables with the resampled gridded values for quick FastAPIs REST endpoint responses.
