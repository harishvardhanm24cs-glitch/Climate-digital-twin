# Module 3 Architecture: Climate Analysis Engine

This document details the architectural boundaries, component blocks, and data flows of the Climate Analysis Engine.

## Structural Boundaries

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
|               Climate Analysis Engine                       |
|                              │                              |
|      ┌───────────────────────┼───────────────────────┐      |
|      ▼                       ▼                       ▼      |
| RegionalAnalyzer     SeasonalAnalyzer      TrendAnalyzer    |
| (District ranks)    (Monsoon/Summer pools) (Linear slopes)  |
|      │                       │                       │      |
|      └───────────────────────┼───────────────────────┘      |
|                              ▼                              |
|                     AnalysisRepository                      |
|                  (Persists diagnostic JSONs)                |
+──────────────────────────────┼──────────────────────────────+
                               │
                               ▼
                    Serialized Ingestion:
    analysis_report.json, regional_statistics.json, etc.
                               │
                               ▼
+─────────────────────────────────────────────────────────────+
|                         MODULE 4                            |
|               AI Forecasting Ensemble                       |
+─────────────────────────────────────────────────────────────+
```

## Component Block Descriptions

1. **`ClimateAnalysisEngine`**: Orchestrates loading state snapshots, calling calculations, compiling results, and writing logs.
2. **`ClimateStatisticsCalculator`**: Scientific stats processor computing means, variances, and standard deviations.
3. **`RegionalAnalyzer`**: Resolves cell coordinates, assigns districts, and ranks districts.
4. **`SeasonalAnalyzer`**: Segments historic timelines into meteorological pools.
5. **`TrendAnalyzer`**: Calculates linear regression gradients to identify temperature and rainfall vector directions.
