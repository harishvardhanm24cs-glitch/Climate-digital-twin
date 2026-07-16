# Module 3 – Phase 3.4: Climate Anomaly Engine

This module implements the **Climate Anomaly Engine** capabilities of the Bharat Climate Twin Platform. It compares current observations with historical baseline timelines retrieved via Module 2 `TwinQueryEngine` to derive rainfall and temperature anomaly deviations, percentage difference deviations, and Z-scores.

## Directory Layout
```
module3_climate_anomalies/
  ├── backend/
  │     ├── anomaly_config.py       # Deviation and Z-score limits configs
  │     ├── anomaly_logger.py       # Logger configurations writing to logs/climate_anomalies.log
  │     ├── anomaly_serializer.py   # Custom JSON type encoders
  │     ├── rainfall_anomalies.py   # Percentage differences and rainfall Z-scores
  │     ├── temperature_anomalies.py # Max, min, mean deviations and temperature Z-scores
  │     ├── regional_anomalies.py   # District anomaly scores, ranks, and alerts
  │     ├── severity_classifier.py  # maps z-scores into semantic severity categories
  │     ├── anomaly_statistics.py   # Central statistics calculations on deviations
  │     ├── anomaly_validator.py    # Outlier validator range checks
  │     ├── anomaly_repository.py   # Persistent IO of anomaly reports
  │     ├── anomaly_engine.py       # Core execution orchestrator
  │     └── anomaly_manager.py      # Main pipeline manager trigger
  ├── reports/
  │     ├── rainfall_anomalies.json
  │     ├── temperature_anomalies.json
  │     ├── district_anomalies.json
  │     ├── anomaly_summary.json
  │     └── anomaly_statistics.json
  └── docs/
        ├── README.md               # User guide
        ├── Architecture.md         # Component relationships
        ├── Workflow.md             # Execution sequence
        └── DeveloperGuide.md       # Developer extension setups
```

## Getting Started

### Standalone execution
To execute the anomaly detection pipeline script and print verification logs:
```bash
python module3_climate_anomalies/backend/anomaly_engine.py
```

Expected output:
```
Loading Current Digital Twin...
Loading Historical Digital Twin...
Computing Rainfall Anomalies...
Computing Temperature Anomalies...
Computing Regional Anomalies...
Classifying Severity...
Generating Reports...
Climate Anomaly Engine Ready
```

### Running unit tests
To run the automated tests covering streak calculation and statistics:
```bash
python -m unittest tests.test_climate_anomalies -v
```
