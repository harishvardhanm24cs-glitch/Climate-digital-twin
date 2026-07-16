# Workflow — Climate Readiness Assessment Engine

## Pipeline Sequence

```
1. ClimateReadinessManager.run()
   └── Load 5 JSON files from GLOBAL_REPORTS_DIR (Phase 3.5 outputs)

2. ClimateReadinessEngine.run_assessment()
   ├── RepositoryQualityAssessment.assess(snapshot)
   ├── FeatureCompletenessAssessment.assess(features)
   ├── SpatialReadinessAssessment.assess(district_dict)
   ├── TemporalReadinessAssessment.assess(metadata)
   └── MetadataIntegrityAssessment.assess(metadata)

3. Compute composite AI Readiness Score (weighted sum)

4. ReadinessValidator.validate(dimension_scores)

5. RecommendationEngine.generate(scores, details)

6. Persist 6 output files:
   ai_readiness_report.json
   repository_quality.json
   feature_quality.json
   spatial_readiness.json
   temporal_readiness.json
   recommendations.json
```

## Gate Decision Tree

```
ALL dimensions ≥ minimum?
    Yes → Gate PASS → Module 4 receives ai_readiness_report.json
    No  → Gate FAIL → Recommendations generated → Re-run blocking phase(s)
```

## Semantic Versioning

Phase 3.6 reports consume `repository_metadata.json`'s `version` field as provenance.
When Phase 3.5 bumps its version, Phase 3.6 re-assesses from scratch.
