# Module 3 Workflow: Climate Anomaly Engine

This document details the step-by-step anomaly calculation workflow executed by the Climate Anomaly Engine.

## Step-by-Step Anomaly Calculation Sequence

```mermaid
sequenceDiagram
    participant Manager as ClimateAnomalyManager
    participant Engine as ClimateAnomalyEngine
    participant Query as TwinQueryEngine
    participant Rain as RainfallAnomalyCalculator
    participant Temp as TemperatureAnomalyCalculator
    participant Classifier as ClimateSeverityClassifier
    participant Repo as AnomalyRepository

    Manager->>Engine: run_pipeline()
    
    activate Engine
    Engine->>Query: query_current_state()
    Query-->>Engine: List[StateSnapshot] (Current Twin)
    
    loop For each snapshot
        Engine->>Query: query_historical_state(grid_id)
        Query-->>Engine: List[StateSnapshot] (30-day historical timeline)
        
        Engine->>Rain: compute(current, mean, std)
        Rain-->>Engine: Rain anomaly dict
        
        Engine->>Temp: compute(current_max, current_min, hist_max, hist_min)
        Temp-->>Engine: Temp anomaly dict
    end
    
    Engine->>Engine: Run RegionalAnomalyCalculator
    Engine->>Classifier: classify(z_score)
    Classifier-->>Engine: Severity tag
    
    Engine->>Repo: save_rainfall_anomalies()
    Repo-->>Engine: Saved path
    
    Engine->>Repo: save_temperature_anomalies()
    Repo-->>Engine: Saved path
    
    Engine-->>Manager: Validation Report (PASS)
    deactivate Engine
```

## Description of Steps

1. **Current State Queries**: Loads active grid observations.
2. **Historical Timeline Queries**: Queries past 30 days of observations per grid to compile means and standard deviations.
3. **Index Comparison**: Passes values to sub-calculators (deviations, percentages, Z-scores).
4. **District Aggregation**: Groups results by district and ranks them.
5. **Severity Classification**: Maps Z-scores into standardized semantic warning categories.
6. **Serialization**: Saves JSON profiles to local and global reports folder.
