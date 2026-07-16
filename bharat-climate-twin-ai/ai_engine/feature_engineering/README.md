# Climate Feature Engineering Package (`ai_engine/feature_engineering`)

The **Climate Feature Engineering Engine** (Phase 2C.2) transforms Digital Twin state observations into 40+ high-dimensional AI-ready feature tensors for downstream multi-horizon forecast engines, anomaly detectors, and decision support modules.

## Package Architecture

```
ai_engine/feature_engineering/
├── feature_engine.py       # Core 40+ feature extraction pipeline & standalone entrypoint
├── feature_manager.py      # Pipeline coordinator & lifecycle manager
├── feature_repository.py   # Consumes Phase 2C.1 intelligence states
├── feature_validator.py    # Checks missing/NaN/inf values, outliers, & generates report
├── feature_statistics.py   # Computes mean, median, percentiles, & correlation matrix
├── feature_serializer.py   # Exports CSV, Parquet, Metadata, and Schema files
├── feature_config.py       # Configuration windows & thresholds
├── feature_logger.py       # Structured logger writing to logs/feature_engineering.log
└── README.md               # Module overview
```

## Generated Outputs
- `ai_ready_dataset.csv` & `ai_ready_dataset.parquet`
- `feature_statistics.json`
- `feature_metadata.json`
- `feature_schema.json`
- `feature_validation_report.json`

## Execution

```bash
py ai_engine/feature_engineering/feature_engine.py
```
