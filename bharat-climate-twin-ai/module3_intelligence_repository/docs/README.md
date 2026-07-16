# Module 3 – Phase 3.5: Climate Intelligence Repository

This module implements the **Climate Intelligence Repository** of the Bharat Climate Twin Platform. It serves as the **single source of validated, versioned climate intelligence** for downstream Module 4 (AI Prediction), Module 5 (Scenario Simulation), and Module 6 (Visualization).

## Key Design Principle

```
Module 4 AI  →  ClimateRepositoryService.getCurrentAnalysis()
Module 5 Sim →  ClimateRepositoryService.getCurrentIndices()
Module 6 Viz →  ClimateRepositoryService.getCurrentAnomalies()
```

**No module ever touches PostgreSQL directly.** All climate intelligence is accessed via the service layer.

## Directory Layout

```
module3_intelligence_repository/
  ├── backend/
  │     ├── repository_config.py       # Output directory configuration
  │     ├── repository_logger.py       # Logging to logs/intelligence_repository.log
  │     ├── repository_serializer.py   # Custom JSON type encoders
  │     ├── repository_cache.py        # In-memory TTL cache layer
  │     ├── repository_validator.py    # Snapshot schema validator
  │     ├── analysis_repository.py     # Phase 3.1 analysis data loader
  │     ├── feature_repository.py      # Phase 3.2 feature data loader
  │     ├── indices_repository.py      # Phase 3.3 indices data loader
  │     ├── anomaly_repository.py      # Phase 3.4 anomaly data loader
  │     ├── repository_service.py      # Public API service (no SQL)
  │     └── repository_manager.py      # Build orchestrator & versioning
  ├── reports/
  │     ├── current_analysis.json
  │     ├── current_features.json
  │     ├── current_indices.json
  │     ├── current_anomalies.json
  │     ├── repository_metadata.json
  │     └── repository_health.json
  └── docs/
        ├── README.md
        ├── Architecture.md
        ├── Workflow.md
        └── DeveloperGuide.md
```

## Getting Started

### Standalone execution
```bash
python module3_intelligence_repository/backend/repository_manager.py
```

Expected output:
```
Loading Climate Analysis...
Loading Climate Features...
Loading Climate Indices...
Loading Climate Anomalies...
Building Repository Snapshot...
Generating Repository Metadata...
Repository Health Check Passed...
Climate Intelligence Repository Ready
```

### Running unit tests
```bash
python -m unittest tests.test_intelligence_repository -v
```
