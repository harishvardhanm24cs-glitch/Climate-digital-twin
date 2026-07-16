# Module 2 – Phase 2.1: Climate State Engine Documentation

## Overview

The **Climate State Engine** is the core orchestration layer of the **Climate Digital Twin**. It transforms harmonized climate observations from the **National Climate Repository (Module 1)** into a living in-memory cached state representation of every Tamil Nadu and All-India grid cell.

## State Lifecycle

```
Harmonized Repository Load
        │
        ▼
Grid Snapshot Initialization (StateSnapshot)
        │
        ▼
Version Delta Detection (has_changes?)
        │
        ├── YES → Increment Semantic Version (StateVersioningEngine)
        │
        └── NO → Keep Version, Update Timestamp
        │
        ▼
Serialize to JSON (StateSerializer → current_state.json)
        │
        ▼
Dispatch downstream sync events
```

## Grid Cell State Schema

```json
{
  "grid_id": "TN_00425",
  "timestamp": "2026-06-28T00:00:00Z",
  "rainfall_mm": 21.4,
  "max_temperature_c": 34.2,
  "min_temperature_c": 25.0,
  "status": "CURRENT",
  "version": 1
}
```

## Status Labels

| Status | Trigger |
|:---|:---|
| `CURRENT` | Latest validated observation |
| `WARNING` | Rainfall ≥ 150 mm or MaxTemp ≥ 40 °C |
| `CRITICAL` | Risk score ≥ 4.0 or MaxTemp ≥ 45 °C |

## Key Modules

| Module | Responsibility |
|:---|:---|
| `state_logger.py` | Structured log writes to `logs/state_engine.log` |
| `state_versioning.py` | Semantic patch version increments |
| `state_snapshot.py` | Grid-level observation dataclass |
| `state_serializer.py` | JSON export to `current_state.json` |
| `state_repository.py` | Bridge reading harmonized repository |
| `state_manager.py` | Core orchestrator |
