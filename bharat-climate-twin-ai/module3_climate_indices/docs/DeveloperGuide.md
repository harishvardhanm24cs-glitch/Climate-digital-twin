# Module 3 Developer Guide: Climate Indices Engine

This guide is for developers maintaining or adding indices to the Climate Indices Engine.

## Adding a New Scientific Index

To add a new indicator:

1. **Locate the correct calculator**:
   - For rainfall streaks or totals, use [`rainfall_indices.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_climate_indices/backend/rainfall_indices.py).
   - For temperature stress or averages, use [`temperature_indices.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_climate_indices/backend/temperature_indices.py).
2. **Add calculations**:
   - Add calculations inside the `compute` method and update the returned dict.
3. **Register the feature**:
   - Ensure the index is mapped inside [`indices_engine.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_climate_indices/backend/indices_engine.py).
4. **Update tests**:
   - Add assertions inside [`tests/test_climate_indices.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/tests/test_climate_indices.py) to check the index is successfully created.

## Database Sandbox Rules

* **Rule 1**: Never import SQLAlchemy session makers or query PostgreSQL databases from indices packages. Use the `TwinQueryEngine` mediator.
* **Rule 2**: Ensure all numeric values are serialized to native float/int types inside serializers.
