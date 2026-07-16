# Enterprise Climate Intelligence Engine Architecture Documentation

## Executive Summary

The **Climate Intelligence Engine** forms Phase 2C.1 of the Bharat Climate Twin AI initiative. Designed according to strict SOLID principles and the Repository Pattern, this layer insulates underlying state persistence from downstream machine learning workflows.

## System Architecture & Data Flow

```
+------------------------+
| PostgreSQL + PostGIS  |
+------------------------+
           |
           v (Persistence Layer)
+------------------------+
| Digital Twin Core      |
+------------------------+
           |
           v (State Snapshots)
+-------------------------------------------------+
| Climate Intelligence Engine                     |
|  - IntelligenceRepository                       |
|  - IntelligenceEngine (Validation & Quality)    |
|  - StateQualityMetrics                          |
|  - EventDispatcher (Pub/Sub)                    |
+-------------------------------------------------+
           |
           +-----------------------+-----------------------+
           |                       |                       |
           v                       v                       v
+---------------------+ +---------------------+ +---------------------+
| AI Forecast Engine  | | Anomaly Engine      | | Decision Support    |
+---------------------+ +---------------------+ +---------------------+
```

## Modular Components

1. **`intelligence_engine.py`**: Coordinates validation checks, completeness scoring, data quality indexing, and serialization to `intelligence_state.json`.
2. **`intelligence_manager.py`**: Manages engine lifecycle and dependency injection.
3. **`intelligence_repository.py`**: Wraps `StateManager` and `StateRepository`, preventing direct SQL database communication.
4. **`intelligence_config.py`**: Houses configurations, thresholds, and future satellite placeholders (INSAT-3D, Bhuvan, MOSDAC).
5. **`event_dispatcher.py`**: Implements pub/sub messaging (`NEW_STATE`, `ALERT_GENERATED`, etc.).

## National Deployment Scalability

The engine is engineered to scale seamlessly from regional grid operations (e.g. Tamil Nadu) to the entire Indian subcontinent without structural refactoring. Vectorized state normalization and loosely coupled event dispatches ensure high-throughput processing across thousands of simultaneous 0.25° spatial grid cells.
