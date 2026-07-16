# Historical Timeline Engine Architecture (Phase 2B.3)

The Historical Timeline Engine is responsible for capturing, storing, navigating, comparing, and replaying historical states of the Digital Twin.

```mermaid
graph TD
    subgraph Timeline Engine Abstraction
        TM[TimelineManager]
        RE[Replay Engine]
        CP[Comparison Engine]
        NV[Navigation Engine]
        TM --> RE
        TM --> CP
        TM --> NV
    end

    subgraph Storage Layout
        CH[timeline_checkpoint_*.json]
        DL[timeline_delta_*.json]
        TM --> CH
        TM --> DL
    end

    subgraph Database Fallback
        SR[StateRepository]
        PG[(PostgreSQL)]
        TM --> SR
        SR --> PG
    end
```

---

## Core Operations

### 1. Efficient Storage Layout (Checkpoints & Deltas)
To store climate histories without consuming excess disk space, `TimelineManager` uses a delta-compression layout:
- **Checkpoints**: Full serializations of active states, saved periodically (e.g., every 7 snapshot dates). These serve as the baseline state.
- **Deltas**: Daily update logs storing:
  - `added`: Full snapshots of newly added grid cells.
  - `removed`: Lists of grid IDs deleted from active states.
  - `updated`: Specific parameter changes (`rainfall`, `max_temperature`, etc.) of existing grid cells.

### 2. State Reconstruction
To get the state for any `target_date`:
1. Find the latest checkpoint date `chk_date` where `chk_date <= target_date`.
2. Load the full snapshots from that checkpoint.
3. Locate all delta files matching dates `d` where `chk_date < d <= target_date`.
4. Sort delta files chronologically and apply the modifications sequentially.

### 3. Chronological Replay
- `replay_timeline(start_date, end_date, step_unit)`: Iteratively advances from `start_date` to `end_date` by `step_unit` (days, weeks, months), reconstructs the state for each step, and returns the sequence. This is optimized for playing history in user interfaces.

### 4. Time Navigation
- `time_navigation(current_date, steps, unit)`: Moves forward or backward safely along the timeline, resolving calendar-month and week boundaries. Reconstructs and returns the state at the target destination date.

### 5. Timeline Comparison & Parameter Drift
- `compare_timelines(date1, date2)`: Loads reconstructed states for both dates, compares meteorological parameters cell-by-cell, and computes a drift report including:
  - Coordinate drifts (`temperature_change`, `rainfall_change`, `risk_score_change`).
  - High-level summaries (average max temp drift, total rainfall change, cells with largest risk progression).

### 6. Temporal Aggregations
- `get_aggregated_history(grid_id, start_date, end_date, resolution)`: Group climate parameters chronologically:
  - **`weekly`**: Groups daily snapshots into 7-day windows starting from `start_date`, computing average temperatures, average risk scores, and total rainfall.
  - **`monthly`**: Groups daily snapshots into calendar months (year/month blocks) computing monthly averages and totals.
