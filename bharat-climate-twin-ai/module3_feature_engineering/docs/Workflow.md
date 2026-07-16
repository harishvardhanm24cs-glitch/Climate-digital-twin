# Module 3 Workflow: Climate Feature Engineering

This document details the step-by-step feature extraction workflow executed by the Climate Feature Engineering Engine.

## Step-by-Step Feature Extraction Sequence

```mermaid
sequenceDiagram
    participant Manager as ClimateFeatureManager
    participant Engine as ClimateFeatureEngine
    participant Query as TwinQueryEngine
    participant Generator as FeatureGenerators
    participant Validator as ClimateFeatureValidator
    participant Serializer as ClimateFeatureSerializer

    Manager->>Engine: execute_pipeline()
    
    activate Engine
    Engine->>Query: query_current_state()
    Query-->>Engine: List[StateSnapshot]
    
    loop For each snapshot
        Engine->>Generator: Generate features
        Note over Generator: temporal, spatial, climate, statistical, quality
        Generator-->>Engine: Feature dict row
    end
    
    Engine->>Engine: Compile Pandas DataFrame
    
    Engine->>Validator: validate_dataset(df)
    Validator-->>Engine: Validation report (PASS)
    
    Engine->>Serializer: serialize_dataset(df)
    Note over Serializer: Write CSV, Parquet, schema & metadata
    Serializer-->>Engine: Saved paths
    
    Engine-->>Manager: DataFrame
    deactivate Engine
```

## Description of Steps

1. **Query observations**: The feature engine loads baseline snapshots from the twin query engine.
2. **Execute sub-generators**: Maps snapshots sequentially to derive calendar, coordinate, rolling, and z-score vectors.
3. **DataFrame compilation**: Packs calculated dictionaries into a single pandas dataframe structure.
4. **Boundary Validation**: Checks for missing columns, boundary violations, and writes a validation report.
5. **Serialization**: Exports datasets to Parquet and CSV formats along with schema JSONs.
