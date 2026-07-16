# Architecture — Climate Readiness Assessment Engine

## Dimension Scoring

| Dimension | Assessment Class | Weight | Minimum Threshold |
|-----------|-----------------|--------|-------------------|
| Repository Completeness | `RepositoryQualityAssessment` | 20% | 80% |
| Feature Completeness | `FeatureCompletenessAssessment` | 20% | 80% |
| Intelligence Quality | (proxy = repo score) | 20% | 80% |
| Temporal Coverage | `TemporalReadinessAssessment` | 20% | 70% |
| Spatial Coverage | `SpatialReadinessAssessment` | 15% | 60% |
| Metadata Integrity | `MetadataIntegrityAssessment` | 5% | 80% |

## Composite Score Formula

```
AI_Readiness_Score = Σ (dimension_score × weight)
```

If **any** dimension falls below its minimum threshold, the Gate status = `FAIL` and the engine generates a `CRITICAL` or `WARNING` recommendation.

## Gate Logic

```
ReadinessValidator.validate(dim_scores)
  → For each dimension: actual_score >= MINIMUM_SCORE
  → gate_passed = all(passed for each dimension)
  → status = "PASS" | "FAIL"
```

## Output Report Schema

```json
{
  "timestamp": "ISO-8601",
  "ai_readiness_score": 96.0,
  "dimension_scores": { ... },
  "gate": { "gate_passed": true, "status": "PASS", "violations": [], "checks": { ... } },
  "repository_quality": { ... },
  "feature_quality": { ... },
  "spatial_readiness": { ... },
  "temporal_readiness": { ... },
  "metadata_integrity": { ... },
  "recommendations": [ ... ]
}
```
