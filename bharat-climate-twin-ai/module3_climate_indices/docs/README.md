# Module 3 – Phase 3.3: Climate Indices Engine

This module implements the **Climate Indices Engine** capabilities of the Bharat Climate Twin Platform. It computes scientifically meaningful indicators (such as CWD, CDD, daily mean, range, maximum temperature limit, heat stress index, and stability indices) from the Digital Twin observations retrieved via Module 2 `TwinQueryEngine`.

## Directory Layout
```
module3_climate_indices/
  ├── backend/
  │     ├── indices_config.py       # Default thresholds & report folder configurations
  │     ├── indices_logger.py       # Logger configurations writing to logs/climate_indices.log
  │     ├── indices_serializer.py   # Custom JSON type serialization encoders
  │     ├── rainfall_indices.py     # CWD, CDD, intensity and rolling rainfall averages
  │     ├── temperature_indices.py  # Averages, range limits, heat stresses, stability
  │     ├── regional_indices.py     # District aggregates, comparisons, and rankings
  │     ├── indices_statistics.py   # Statistics summaries (variance, standard deviations)
  │     ├── indices_validator.py    # Outlier boundary validator checks
  │     ├── indices_repository.py   # Persistent IO of index reports
  │     ├── indices_engine.py       # Core execution orchestrator
  │     └── indices_manager.py      # Main pipeline manager trigger
  ├── reports/
  │     ├── climate_indices.json
  │     ├── district_indices.json
  │     ├── rainfall_indices.json
  │     ├── temperature_indices.json
  │     └── climate_index_statistics.json
  └── docs/
        ├── README.md               # User guide
        ├── Architecture.md         # Component relationships
        ├── Workflow.md             # Execution sequence
        └── DeveloperGuide.md       # Developer extension setups
```

## Getting Started

### Standalone execution
To execute the index calculation pipeline script and print verification logs:
```bash
python module3_climate_indices/backend/indices_engine.py
```

Expected output:
```
Loading Climate Features...
Computing Rainfall Indices...
Computing Temperature Indices...
Computing Regional Indices...
Generating Statistics...
Generating Reports...
Climate Indices Engine Ready
```

### Running unit tests
To run the automated tests covering streak calculation and statistics:
```bash
python -m unittest tests.test_climate_indices -v
```
