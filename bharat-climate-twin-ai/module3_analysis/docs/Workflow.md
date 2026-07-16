# Module 3 Workflow: Climate Analysis Engine

This document details the step-by-step diagnostic workflow executed by the Climate Analysis Engine.

## Step-by-Step Diagnostic Sequence

```mermaid
sequenceDiagram
    participant Manager as ClimateAnalysisManager
    participant Engine as ClimateAnalysisEngine
    participant Query as TwinQueryEngine
    participant Stats as ClimateStatisticsCalculator
    participant Repo as AnalysisRepository

    Manager->>Engine: run_full_analysis()
    
    activate Engine
    Engine->>Query: query_current_state()
    Query-->>Engine: List[StateSnapshot]
    
    Engine->>Stats: compute_summary(temperatures)
    Stats-->>Engine: Dict (Mean, Var, Dev)
    
    Engine->>Stats: compute_summary(rainfalls)
    Stats-->>Engine: Dict (Mean, Var, Dev)
    
    Engine->>Engine: Run RegionalAnalyzer
    Note over Engine: Map cells to districts & rank
    
    Engine->>Query: query_historical_state(grid_id)
    Query-->>Engine: List[StateSnapshot] (historical series)
    
    Engine->>Engine: Run SeasonalAnalyzer & TrendAnalyzer
    Note over Engine: Segment seasons & calculate regression slopes
    
    Engine->>Repo: save_analysis_report()
    Repo-->>Engine: saved path
    
    Engine->>Repo: save_regional_statistics()
    Repo-->>Engine: saved path
    
    Engine-->>Manager: Summary Dict (SUCCESS)
    deactivate Engine
```

## Description of Steps

1. **Instantiation**: The analysis manager instantiates the twin query engine dependencies.
2. **Current State Query**: Reads active climate snapshots across Tamil Nadu grids.
3. **Descriptive Calculation**: Computes averages and standard deviations.
4. **Administrative Grouping**: Maps cells to administrative districts and ranks them.
5. **Timeline Diagnostics**: Traverses past observations, segmenting values into Monsoon, Summer, and Winter pools.
6. **Slope Regression**: Fits linear gradients over rainfall and temperature timelines.
7. **Report Persistence**: Writes outputs to local `module3_analysis/data/` and global `reports/` directories.
