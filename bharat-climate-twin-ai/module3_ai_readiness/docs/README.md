# Module 3 – Phase 3.6: Climate Readiness Assessment Engine

## Purpose

The Climate Readiness Assessment Engine verifies that all climate intelligence products generated across Phases 3.1–3.5 are **complete, consistent, fresh, and suitable for AI forecasting**.

It answers one question:

> _"Is the Climate Intelligence Repository ready for Module 4 AI Prediction?"_

## This Phase Does NOT

- Train AI models
- Generate rainfall or temperature forecasts
- Simulate future climate scenarios

## Architecture

```
Module 3 Intelligence Repository (Phase 3.5)
    │
    ▼
ClimateReadinessManager
    │  Load upstream JSON files from GLOBAL_REPORTS_DIR
    ▼
ClimateReadinessEngine
    ├── RepositoryQualityAssessment   → repository_quality.json
    ├── FeatureCompletenessAssessment → feature_quality.json
    ├── SpatialReadinessAssessment    → spatial_readiness.json
    ├── TemporalReadinessAssessment   → temporal_readiness.json
    ├── MetadataIntegrityAssessment   (embedded in report)
    ├── ReadinessValidator            → Gate PASS/FAIL
    └── RecommendationEngine          → recommendations.json
                 │
                 ▼
         ai_readiness_report.json
                 │
                 ▼
         Module 4 AI Prediction
```

## Directory Layout

```
module3_ai_readiness/
  backend/
    readiness_config.py          # district list, required keys, score weights
    readiness_logger.py          # logging → logs/ai_readiness.log
    readiness_serializer.py      # custom JSON encoder
    quality_assessment.py        # repository completeness dimension
    feature_assessment.py        # feature completeness dimension
    spatial_assessment.py        # Tamil Nadu district coverage dimension
    temporal_assessment.py       # snapshot freshness & lineage dimension
    metadata_assessment.py       # metadata integrity dimension
    readiness_validator.py       # gate validator (minimum thresholds)
    recommendation_engine.py     # corrective action generator
    readiness_repository.py      # JSON file output layer
    readiness_engine.py          # main orchestrator + standalone demo
    readiness_manager.py         # loads Phase 3.5 files & drives engine
```

## Getting Started

### Standalone demo

```bash
python -m module3_ai_readiness.backend.readiness_engine
```

Output:
```
Loading Climate Intelligence Repository...
Assessing Repository Quality...
Assessing Feature Completeness...
Assessing Spatial Coverage...
Assessing Temporal Coverage...
Calculating AI Readiness Score...
Generating Recommendations...
Generating Reports...
Climate Readiness Assessment Ready
```

### Full programmatic assessment

```bash
python -m module3_ai_readiness.backend.readiness_manager
```

### Unit tests

```bash
python -m unittest tests.test_ai_readiness -v
```
