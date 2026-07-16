# Module 3 – Phase 3.1: Climate Analysis Engine

This module implements the **High-Resolution Climate Analysis** capabilities of the Bharat Climate Twin Platform. It processes observation caches and history vectors directly from the Module 2 `TwinQueryEngine` mediator to compile descriptive statistics, regional groupings, seasonal averages, and linear trend diagnostics.

## Directory Layout
```
module3_analysis/
  ├── backend/
  │     ├── analysis_config.py      # Seasons, districts & thresholds configs
  │     ├── analysis_logger.py      # Logger setups to logs/analysis_engine.log
  │     ├── analysis_serializer.py  # JSON custom serialization encoders
  │     ├── analysis_statistics.py  # Central statistics: Mean, Median, Variance
  │     ├── regional_analysis.py    # District groups & rankings
  │     ├── seasonal_analysis.py    # Monsoon/Winter/Summer pools segmentations
  │     ├── trend_analysis.py       # Linear regression trend slopes
  │     ├── analysis_repository.py  # Diagnostics reports persists IO
  │     ├── analysis_engine.py      # Main pipeline executor
  │     └── analysis_manager.py     # Main query engine coordinator
  └── docs/
        ├── README.md               # User manual
        ├── Architecture.md         # Component relationships
        ├── Workflow.md             # Execution sequence
        └── API.md                  # Method signatures
```

## Getting Started

### Standalone execution
To execute the diagnostics builder standalone and print verification logs:
```bash
python module3_analysis/backend/analysis_engine.py
```

Expected output:
```
Loading Digital Twin...
Twin Loaded Successfully
Running Climate Analysis...
Calculating Regional Statistics...
Calculating Seasonal Statistics...
Generating Trends...
Generating Analysis Reports...
Generating Dashboard Data...
Climate Analysis Engine Ready
```

### Running unit tests
To run the automated tests covering diagnostic computations:
```bash
python -m unittest tests.test_analysis_engine -v
```
