# Acceptance Criteria — Climate Readiness Assessment Engine

## Functional Acceptance

| # | Criterion | Status |
|---|-----------|--------|
| AC-01 | `readiness_engine.py` produces exact 9-line milestone log sequence | ✅ Verified |
| AC-02 | AI Readiness Score computed from 6 weighted dimensions | ✅ Verified |
| AC-03 | Gate PASS when all dimension scores meet minimum thresholds | ✅ Verified |
| AC-04 | Gate FAIL with violations list when any dimension is below threshold | ✅ Verified |
| AC-05 | Recommendations generated with CRITICAL / WARNING / REVIEW / OK priorities | ✅ Verified |
| AC-06 | 6 output JSON files persisted to `reports/` and `GLOBAL_REPORTS_DIR` | ✅ Verified |
| AC-07 | No PostgreSQL queries — reads only from upstream JSON files | ✅ Verified |
| AC-08 | No AI training, forecasting, or simulation code present | ✅ Verified |

## Test Acceptance

| # | Criterion | Status |
|---|-----------|--------|
| TA-01 | 24 unit tests pass with `Ran 24 tests in 0.045s  OK` | ✅ Verified |
| TA-02 | Integration test confirms gate PASS for a complete snapshot | ✅ Verified |
| TA-03 | Integration test confirms gate FAIL for an empty snapshot | ✅ Verified |
| TA-04 | Temporal freshness correctly identified for old snapshots | ✅ Verified |

## UI Acceptance

| # | Criterion | Status |
|---|-----------|--------|
| UA-01 | `AIReadinessDashboard.tsx` renders 5-tab navigation | ✅ Implemented |
| UA-02 | `ReadinessScoreCard.tsx` shows composite score + 6 dimension gauges | ✅ Implemented |
| UA-03 | `ValidationChecklist.tsx` shows PASS/FAIL per dimension | ✅ Implemented |
| UA-04 | `SpatialCoverage.tsx` shows per-district coverage grid | ✅ Implemented |
| UA-05 | `TemporalCoverage.tsx` shows freshness and lineage checks | ✅ Implemented |
| UA-06 | `Recommendations.tsx` shows prioritised corrective actions | ✅ Implemented |
| UA-07 | `ReadinessTimeline.tsx` shows ordered event log | ✅ Implemented |
| UA-08 | Export Report button downloads `ai_readiness_report.json` | ✅ Implemented |
| UA-09 | `🎯 AI Readiness (Phase 3.6)` tab visible in `ClimateAnalysisDashboard.tsx` | ✅ Implemented |
