# Module 3 Workflow: Climate Indices Engine

This document details the step-by-step indices calculation workflow executed by the Climate Indices Engine.

## Step-by-Step Indices Calculation Sequence

```mermaid
sequenceDiagram
    participant Manager as ClimateIndicesManager
    participant Engine as ClimateIndicesEngine
    participant Query as TwinQueryEngine
    participant Rain as RainfallIndicesCalculator
    participant Temp as TemperatureIndicesCalculator
    participant Repo as IndicesRepository

    Manager->>Engine: run_pipeline()
    
    activate Engine
    Engine->>Query: query_current_state()
    Query-->>Engine: List[StateSnapshot]
    
    loop For each snapshot
        Engine->>Query: query_historical_state(grid_id)
        Query-->>Engine: List[StateSnapshot] (30-day timeline)
        
        Engine->>Rain: compute(rainfall_list)
        Rain-->>Engine: Rain index dict
        
        Engine->>Temp: compute(max_temp_list, min_temp_list)
        Temp-->>Engine: Temp index dict
    end
    
    Engine->>Engine: Run RegionalIndicesCalculator
    
    Engine->>Repo: save_climate_indices()
    Repo-->>Engine: Saved path
    
    Engine->>Repo: save_district_indices()
    Repo-->>Engine: Saved path
    
    Engine-->>Manager: Validation Report (PASS)
    deactivate Engine
```

## Description of Steps

1. **Active State Queries**: Loads active grid snapshots.
2. **Historical Timeline Queries**: Queries past 30 days of observations per grid.
3. **Index Compilation**: Passes daily sequences to sub-calculators (CWD, CDD, averages, stability).
4. **District Aggregation**: Groups results and ranks districts.
5. **Serialization**: Saves JSON profiles to local and global reports folder.
