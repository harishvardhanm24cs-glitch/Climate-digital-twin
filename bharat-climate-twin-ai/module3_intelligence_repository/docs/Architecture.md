# Module 3 Architecture: Climate Intelligence Repository

## Structural Diagram

```
+──────────────────────────────────────────────────────────────+
|                      MODULE 3 OUTPUTS                        |
|  Phase 3.1 Analysis  │ Phase 3.2 Features                   |
|  Phase 3.3 Indices   │ Phase 3.4 Anomalies                  |
+──────────────────────────────────────────────────────────────+
                               │
                               ▼ (load via sub-repositories)
+──────────────────────────────────────────────────────────────+
|                   MODULE 3 – PHASE 3.5                       |
|              Climate Intelligence Repository                  |
|                                                              |
|  ┌─────────────────────────────────────────────────────┐     |
|  │          ClimateRepositoryManager (Orchestrator)     │     |
|  │  - Semantic versioning (v1.0.0, v1.1.0...)           │     |
|  │  - Lineage tracking (Module 2, 3.1-3.4 versions)    │     |
|  │  - Snapshot validation and health reporting          │     |
|  └──────────────────────────┬──────────────────────────┘     |
|                             │                                 |
|  ┌──────────────────────────▼──────────────────────────┐     |
|  │          ClimateRepositoryService (Public API)       │     |
|  │  getCurrentAnalysis()   getHistoricalAnalysis()      │     |
|  │  getCurrentFeatures()   getRegionalSummary()         │     |
|  │  getCurrentIndices()    getDistrictSummary()          │     |
|  │  getCurrentAnomalies()  getMetadata()                │     |
|  └──────────────────────────┬──────────────────────────┘     |
|                             │                                 |
|         ┌───────────────────┼──────────────────────────┐     |
|         │              RepositoryCache                  │     |
|         │        (TTL=5min, sub-millisecond hits)       │     |
|         └───────────────────────────────────────────────┘     |
+──────────────────────────────────────────────────────────────+
                               │
          ┌────────────────────┼────────────────────┐
          ▼                    ▼                    ▼
     Module 4              Module 5            Module 6
  AI Prediction         Simulation          Dashboard
```

## Component Descriptions

| Component | Responsibility |
|-----------|----------------|
| `ClimateRepositoryManager` | Orchestrates build, version, validate, persist |
| `ClimateRepositoryService` | Single API surface for all downstream modules |
| `RepositoryCache` | In-memory TTL cache preventing redundant I/O |
| `RepositoryValidator` | Schema conformance checks on snapshots |
| `*_repository.py` | Per-domain data loaders (no SQL) |
