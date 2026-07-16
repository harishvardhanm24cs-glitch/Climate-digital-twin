# Module 3 Architecture: Climate Feature Engineering

This document details the architectural boundaries, component blocks, and data models of the Climate Feature Engineering Engine.

## Spatial and Structural Boundaries

To protect database integrity and conform to the modular isolation requirements of the ISRO system, Module 3 is prohibited from querying PostgreSQL tables. It accesses data strictly via the Module 2 `TwinQueryEngine` mediator.

```
+─────────────────────────────────────────────────────────────+
|                         MODULE 2                            |
|             PostgreSQL / PostGIS / Memory Cache             |
|                              │                              |
|                              ▼                              |
|                      TwinQueryEngine                        |
+──────────────────────────────┼──────────────────────────────+
                               │ (Exclusively query state)
                               ▼
+─────────────────────────────────────────────────────────────+
|                         MODULE 3                            |
|               Climate Feature Engineering                   |
|                              │                              |
|   ┌──────┬───────────────────┼───────────────────┬──────┐   |
|   ▼      ▼                   ▼                   ▼      ▼   |
| Temporal Spatial          Climate           Statistical Quality|
|                                                             |
|                              ▼                              |
|                       FeatureValidator                      |
|                     (Boundary checks PASS)                  |
|                              │                              |
|                              ▼                              |
|                      FeatureSerializer                      |
|                  (Persists Parquet / CSV)                   |
+──────────────────────────────┼──────────────────────────────+
                               │
                               ▼
                      Model-Ready Inputs:
              ai_ready_dataset.parquet / CSV
                               │
                               ▼
+─────────────────────────────────────────────────────────────+
|                         MODULE 4                            |
|                 AI Prediction Ensemble                      |
+─────────────────────────────────────────────────────────────+
```

## Component Block Descriptions

1. **`TemporalFeatureGenerator`**: Extracts temporal indicators including day of year, quarter, season, and monsoon phase.
2. **`SpatialFeatureGenerator`**: Computes spatial lookups, grid densities, neighborhood metrics, and regional averages.
3. **`ClimateFeatureGenerator`**: Computes temperature ranges, daily rainfall differences, linear slopes, and moving averages.
4. **`StatisticalFeatureGenerator`**: Fits baseline deviations and calculates z-scores.
5. **`QualityFeatureGenerator`**: Assigns dataset completeness, freshness, and quality index scores.
