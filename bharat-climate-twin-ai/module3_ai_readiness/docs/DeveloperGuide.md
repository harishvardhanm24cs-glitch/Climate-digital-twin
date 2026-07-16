# Developer Guide — Climate Readiness Assessment Engine

## Adding a New Assessment Dimension

1. Create `my_assessment.py` in `backend/` with a static `assess(data) -> Dict` method.
2. Add its weight to `SCORE_WEIGHTS` in `readiness_config.py`.
3. Add its minimum threshold to `ReadinessValidator.MINIMUM_SCORES`.
4. Call it inside `ClimateReadinessEngine.run_assessment()`.
5. Add a `save_*` method to `ReadinessRepository`.
6. Add a `RecommendationEngine.generate()` branch for the new dimension.
7. Write tests in `tests/test_ai_readiness.py`.

## Architecture Rules

- **Never** import SQLAlchemy, psycopg2, or any DB session here.
- **Never** call Module 4/5/6 from this module — data flows **downstream only**.
- **Always** load input data from JSON files produced by Phase 3.5.
- **Never** add climate analysis, anomaly detection, or feature engineering here.

## Score Weights Must Sum to 1.0

Verify after adding a new dimension:
```python
sum(SCORE_WEIGHTS.values()) == 1.0
```

## Readiness Gate Thresholds

The minimum scores in `ReadinessValidator.MINIMUM_SCORES` are production safety
floors. Do **not** lower them without consensus from the AI architecture team.
