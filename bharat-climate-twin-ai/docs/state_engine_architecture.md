# Digital Twin State Engine Architecture & Design

The **Digital Twin State Engine** represents the core state tracking layer of Phase 2B.1 in the Bharat Climate Twin AI platform. Its purpose is to track the real-time (latest) spatial-temporal meteorological state of all grid cells in the Digital Twin, evaluate status alerts, version changes chronologically, and serialize snapshots for historical analysis or UI maps consumption.

---

## 1. System Architecture

The engine is structured under `climate_twin_core/state_engine/` and strictly operates using the Repository Pattern to decouple logic from SQL/database execution schemas:

```mermaid
graph TD
    DB[(PostgreSQL + PostGIS)]
    SR[StateRepository]
    SM[StateManager]
    SS[StateSnapshot]
    SZ[StateSerializer]
    CS[current_state.json]
    SH[(state_history/)]

    DB <-->|SQLAlchemy ORM| SR
    SR -->|Constructs| SS
    SR -->|Loads Snapshots| SM
    SM -->|Active States Map| SZ
    SZ -->|Saves snapshot| CS
    SZ -->|Archives versions| SH
```

*   **`StateSnapshot`**: Represents the meteorological and status attributes of a single grid cell centroid at a given datetime.
*   **`StateSerializer`**: Timezone-aware UTF-8 JSON encoder and decoder.
*   **`StateRepository`**: Decouples query actions. Calls database tables public/climate schema solely through the SQLAlchemy session.
*   **`StateManager`**: Orchestrates state tracking, refreshes parameters chronologically, resolves delta conflicts, and manages version counters.

---

## 2. Dynamic State Status Thresholds

The status of each grid cell snapshot is calculated dynamically based on predefined environmental safety bounds:

| Status | Trigger Condition | Severity | Description |
| :--- | :--- | :--- | :--- |
| **`CRITICAL`** | `risk_score >= 4.0` OR `max_temperature >= 45.0` | High | High-risk anomalies or extreme heat waves active. |
| **`WARNING`** | `risk_score >= 2.0` OR `max_temperature >= 40.0` OR `rainfall >= 150.0` | Medium | Incipient drought conditions, moderate heat, or heavy precipitation. |
| **`NORMAL`** | Otherwise | Low | Meteorological parameters within standard safety thresholds. |

---

## 3. Serialization Schema

Snapshots are serialized into a timezone-aware ISO 8601 JSON format. Numeric fields handle floating point representation or null values (`null`) cleanly:

```json
{
    "meta": {
        "engine_version": "1.1",
        "compiled_at": "2026-06-25T18:00:00Z",
        "snapshot_date": "2026-06-25",
        "total_grid_cells": 1
    },
    "grids": [
        {
            "grid_id": "IN_TN_G_1300_8025",
            "timestamp": "2026-06-25T00:00:00Z",
            "rainfall": 12.5,
            "max_temperature": 38.2,
            "min_temperature": 24.5,
            "risk_score": 1.8,
            "status": "NORMAL",
            "last_updated": "2026-06-25T18:04:12Z",
            "version": 2
        }
    ]
}
```

---

## 4. State Versioning & History Archival

### Grid-level Versioning
When the state is refreshed for a date:
1.  If the grid is new, it is initialized at `version = 1`.
2.  If the grid was previously loaded, it is checked for changes via `.has_changes(new_snapshot)` with a float precision tolerance (epsilon: `1e-5`).
3.  If changes exist, a new clone is produced with `version` incremented by 1.
4.  If no changes exist, the manager maintains the existing version number.

### History Archival
`archive_history()` archives current states into `state_history/` as `state_snapshot_<date>_v<archive_version>.json`.
If multiple archives are made for the same date, the system auto-increments the file version number (e.g. `v1`, `v2`, etc.) to prevent overwrites.
