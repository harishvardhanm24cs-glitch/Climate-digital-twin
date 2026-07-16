# Module 3 Workflow: Climate Intelligence Repository

## Build Pipeline Sequence

```mermaid
sequenceDiagram
    participant Mgr as ClimateRepositoryManager
    participant AR as AnalysisRepository
    participant FR as FeatureRepository
    participant IR as IndicesRepository
    participant ANR as AnomalyRepository
    participant Val as RepositoryValidator
    participant Svc as ClimateRepositoryService

    Mgr->>AR: get_all()
    AR-->>Mgr: analysis products dict

    Mgr->>FR: get_all()
    FR-->>Mgr: features products dict

    Mgr->>IR: get_all()
    IR-->>Mgr: indices products dict

    Mgr->>ANR: get_all()
    ANR-->>Mgr: anomaly products dict

    Mgr->>Mgr: Build versioned snapshot + lineage metadata

    Mgr->>Val: validate_snapshot(snapshot)
    Val-->>Mgr: {status: "PASS"}

    Mgr->>Mgr: Persist 6 output JSON files

    Mgr->>Svc: ClimateRepositoryService(snapshot)
    Svc-->>Mgr: Ready service instance
```

## Semantic Versioning Rules

| Change Type | When | Example |
|-------------|------|---------|
| Patch (x.x.1) | New observations only | v1.0.0 → v1.0.1 |
| Minor (x.1.x) | New analysis features added | v1.0.0 → v1.1.0 |
| Major (2.x.x) | Schema changes | v1.0.0 → v2.0.0 |
