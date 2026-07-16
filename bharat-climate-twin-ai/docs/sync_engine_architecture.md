# State Synchronization Engine Architecture (Phase 2B.2)

The State Synchronization Engine is responsible for matching the active states tracked in memory by the Digital Twin `StateManager` with the historical/observational records stored in PostgreSQL.

```mermaid
graph TD
    subgraph Digital Twin Memory
        SM[StateManager]
        AS[Active States]
        SM --> AS
    end

    subgraph Synchronization Core
        SE[StateSyncEngine]
        SS[SyncScheduler]
        MN[SyncMonitor]
        SE --> SM
        SS --> SE
        SE --> MN
    end

    subgraph PostgreSQL Database
        SR[StateRepository]
        CG[(climate_grid)]
        SE --> SR
        SR --> CG
    end

    subgraph Disk Storage
        SL[(logs/sync_logs)]
        MN --> SL
    end
```

---

## Key Features

### 1. Change Detection & State Diff
During synchronization, the engine compares the current state in the database with the Digital Twin's active states for a specific date. The difference is categorized into a `StateDiff` containing:
- **Added**: Grid cells present in PostgreSQL but not in the Digital Twin's active states. (These will be imported into the twin with `version = 1`).
- **Removed**: Grid cells present in the Digital Twin's active states but deleted or missing in PostgreSQL. (These will be removed from the twin's memory).
- **Updated**: Grid cells present in both, but where meteorological parameters (`rainfall`, `max_temperature`, `min_temperature`, `risk_score`) differ.
- **Unchanged**: Grid cells present in both with identical meteorological values (within floating point precision limits).

### 2. Conflict Resolution Strategies
If a grid cell differs between the database and the twin during synchronization, the engine supports two resolution strategies:
- **`db_wins`**: The database values are taken as the source of truth. The twin's active state is updated to match the database values, and its state version is incremented.
- **`twin_wins`**: The twin's state is taken as the source of truth. The database is updated to match the twin's active state values using ORM repository writes.

### 3. Rollback Safety Guarantees
To prevent partial execution corruptions, the synchronization engine implements pre-sync snapshot backups:
1. **Pre-sync backup**: Before applying any changes, the active states for the target date are serialized and saved to `logs/sync_logs/pre_sync_<sync_id>.json`.
2. **Database write recording**: The sync log file preserves the original state of all database rows prior to updates.
3. **Rollback execution**: When calling `rollback(sync_id)`:
   - The engine reads `pre_sync_<sync_id>.json` and restores the manager's active states.
   - If the strategy was `twin_wins` (which writes to the database), the engine reads the original DB snapshots from the log and writes them back to PostgreSQL via ORM, ensuring database state is fully restored.

### 4. Structured JSON Audit Trails
Every synchronization attempt is logged to `logs/sync_logs/sync_<date>_<sync_id>.json`. The log format contains:
- `sync_id`: Unique UUID.
- `timestamp`: UTC ISO-8601 execution time.
- `date`: Ingested date.
- `strategy`: Conflict resolution strategy (`db_wins` / `twin_wins`).
- `status`: SUCCESS or FAILED.
- `counts`: Dictionary with counts of added, removed, updated, and unchanged grids.
- `changes`: Detailed listings of added, removed, and updated fields (including before/after snapshots).
- `duration_seconds`: Total computation duration.
- `error`: Error messages if failed.

---

## Class Definitions

### `StateSyncEngine`
Handles the core comparison, update execution, conflict resolution, and rollback.
- `detect_changes(date_val: date) -> StateDiff`
- `apply_incremental_update(date_val: date, strategy: str) -> Dict[str, Any]`
- `rollback(sync_id: str) -> bool`

### `SyncMonitor`
Handles writing/reading audit files and computing statistics.
- `log_sync_event(event_data: Dict[str, Any]) -> str`
- `get_sync_history() -> List[Dict[str, Any]]`
- `report_summary() -> Dict[str, Any]`

### `SyncScheduler`
Exposes triggers for execution.
- `run_once(date_val: date, strategy: str) -> Dict[str, Any]`
- `schedule_hourly_sync(date_val: Optional[date], strategy: str)`
- `start(interval_seconds: float)`: Starts background thread execution loop for local testing.
- `stop()`: Stops background thread execution loop.
