# Module 3 Architecture: Climate Anomaly Engine

This document details the architectural boundaries, component blocks, and data flows of the Climate Anomaly Engine.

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
|                 Climate Anomaly Engine                      |
|                              │                              |
|         ┌────────────────────┼────────────────────┐         |
|         ▼                    ▼                    ▼         |
| RainfallAnomalyCalc   TemperatureAnomalyCalc RegionalAnomalyCalc
|                              │                              |
|                              ▼                              |
|                    ClimateSeverityClassifier                |
|                  (Maps z-scores to warning tags)            |
|                              │                              |
|                              ▼                              |
|                      AnomalyRepository                      |
|                 (Persists anomaly JSON reports)             |
+──────────────────────────────┼──────────────────────────────+
                               │
                               ▼
                      Climate Anomalies:
      rainfall_anomalies.json, anomaly_summary.json, etc.
                               │
                               ▼
+─────────────────────────────────────────────────────────────+
|                         MODULE 4                            |
|                 AI Prediction Ensemble                      |
+─────────────────────────────────────────────────────────────+
```

## Component Block Descriptions

1. **`RainfallAnomalyCalculator`**: Computes Daily, Weekly, Monthly, and Seasonal precipitation deviations, percentages, and Z-scores.
2. **`TemperatureAnomalyCalculator`**: Computes max, min, mean deviations, daily deviations, and seasonal deviations.
3. **`ClimateSeverityClassifier`**: Maps Z-scores into standardized semantic warning categories (`Normal`, `Above Normal`, `Severely Below Normal`, etc.).
4. **`RegionalAnomalyCalculator`**: Aggregates anomalies across districts, ranks districts by deviation severity, and determines regional alerts.
