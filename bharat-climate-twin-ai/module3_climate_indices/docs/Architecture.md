# Module 3 Architecture: Climate Indices Engine

This document details the architectural boundaries, component blocks, and data flows of the Climate Indices Engine.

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
|                 Climate Indices Engine                      |
|                              │                              |
|         ┌────────────────────┼────────────────────┐         |
|         ▼                    ▼                    ▼         |
| RainfallIndicesCalculator TemperatureCalculator RegionalCalculator
|                              │                              |
|                              ▼                              |
|                     IndicesValidator                        |
|                  (Outlier boundary checks)                  |
|                              │                              |
|                              ▼                              |
|                      IndicesRepository                      |
|                 (Persists index JSON reports)               |
+──────────────────────────────┼──────────────────────────────+
                               │
                               ▼
                      Scientific Indices:
      climate_indices.json, district_indices.json, etc.
                               │
                               ▼
+─────────────────────────────────────────────────────────────+
|                         MODULE 4                            |
|                 AI Prediction Ensemble                      |
+─────────────────────────────────────────────────────────────+
```

## Component Block Descriptions

1. **`RainfallIndicesCalculator`**: Extracts precipitation indicators including consecutive wet/dry day streaks, intensities, and cumulative rainfall.
2. **`TemperatureIndicesCalculator`**: Computes thermal averages, ranges, heat stress indexes, and standard deviations.
3. **`RegionalIndicesCalculator`**: Computes district averages, regional comparisons, and ranks districts.
4. **`IndicesStatisticsCalculator`**: Performs statistical calculations on index parameters.
