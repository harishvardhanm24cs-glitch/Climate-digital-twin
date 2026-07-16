# Module 3 – Phase 3.2: Climate Feature Engineering Engine

This module implements the **Climate Feature Engineering** capabilities of the Bharat Climate Twin Platform. It transforms the Digital Twin observations retrieved via Module 2 `TwinQueryEngine` mediator into a high-dimensional engineered feature dataset conforming to standard AI model input formats.

## Directory Layout
```
module3_feature_engineering/
  ├── backend/
  │     ├── feature_config.py       # Datasets and reports destination configurations
  │     ├── feature_logger.py       # Logger setups to logs/feature_engineering.log
  │     ├── feature_serializer.py   # Dataset exporters (CSV, Parquet, JSON schemas)
  │     ├── temporal_features.py    # Day, month, week, season, monsoon phase indices
  │     ├── spatial_features.py     # Grid IDs, lat/lon buckets, regional means
  │     ├── climate_features.py     # Temperature range, rolling averages, anomalies
  │     ├── statistical_features.py # Z-scores and variance boundary calculations
  │     ├── quality_features.py     # Completeness and confidence index scores
  │     ├── feature_validator.py    # Boundary checks and validation reports
  │     ├── feature_statistics.py   # Heatmap metrics and feature descriptive summaries
  │     ├── feature_repository.py   # Query Engine data retriever interface
  │     ├── feature_engine.py       # Core execution orchestrator
  │     └── feature_manager.py      # Main pipeline manager trigger
  ├── datasets/
  │     ├── ai_ready_dataset.csv
  │     └── ai_ready_dataset.parquet
  ├── reports/
  │     ├── feature_schema.json
  │     ├── feature_metadata.json
  │     ├── feature_statistics.json
  │     └── feature_validation_report.json
  └── docs/
        ├── README.md               # User guide
        ├── Architecture.md         # Architecture boundaries
        ├── Workflow.md             # Execution sequence
        └── DeveloperGuide.md       # Developer setups
```

## Getting Started

### Standalone execution
To execute the feature compiler script and print verification logs:
```bash
python module3_feature_engineering/backend/feature_engine.py
```

Expected output:
```
Loading Digital Twin...
Generating Temporal Features...
Generating Climate Features...
Generating Spatial Features...
Generating Statistical Features...
Generating Quality Features...
Generating AI Ready Dataset...
Generating Reports...
Feature Engineering Engine Ready
```

### Running unit tests
To run the automated tests covering feature transformations:
```bash
python -m unittest tests.test_feature_engineering -v
```
