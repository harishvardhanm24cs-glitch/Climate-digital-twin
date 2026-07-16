# Module 3 Developer Guide: Climate Intelligence Repository

## Adding a New Intelligence Profile

1. **Create a domain-specific sub-repository** in `backend/` (e.g., `extended_features_repository.py`).
2. **Load its output files** from `GLOBAL_REPORTS_DIR` using `_load_file()`.
3. **Add a `get_all()` method** returning a typed dict.
4. **Register it in `ClimateRepositoryManager.build()`** and add to snapshot.
5. **Add a new service method** in `ClimateRepositoryService` (e.g., `getExtendedFeatures()`).
6. **Bump the minor version** in `SEMANTIC_VERSION` (e.g., `1.0.0 → 1.1.0`).
7. **Write tests** in `tests/test_intelligence_repository.py`.

## Database Sandbox Rules

- **NEVER** import SQLAlchemy, psycopg2, or raw DB sessions in this package.
- **ALWAYS** load data from pre-generated JSON files produced by Phases 3.1–3.4.
- **NEVER** add new analysis or anomaly calculations here — only store and serve.

## Cache Invalidation

Call `service._cache.invalidate("current_analysis")` to force a reload on the next request. Use `service._cache.clear()` to reset all cached entries.
