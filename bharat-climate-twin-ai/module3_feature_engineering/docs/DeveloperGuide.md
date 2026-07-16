# Module 3 Developer Guide: Climate Feature Engineering

This guide is for developers maintaining or adding features to the Climate Feature Engineering Engine.

## Adding a New Feature

To add a new engineered feature:

1. **Locate the correct generator**:
   - For calendar-based indicators, use [`temporal_features.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_feature_engineering/backend/temporal_features.py).
   - For geographical-based indicators, use [`spatial_features.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_feature_engineering/backend/spatial_features.py).
   - For rolling/anomalous indicators, use [`climate_features.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_feature_engineering/backend/climate_features.py).
2. **Add calculations**:
   - Write the calculation inside the generator's `generate` method and include it in the returned dictionary.
3. **Register the feature**:
   - Ensure the new feature name is included in the output schema of [`feature_engine.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_feature_engineering/backend/feature_engine.py).
4. **Update tests**:
   - Add assertions inside [`tests/test_feature_engineering.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/tests/test_feature_engineering.py) to check the feature is successfully created.

## Database Sandbox Rules

* **Rule 1**: Never import SQLAlchemy session makers or query PostgreSQL databases from feature engineering packages. Use the `TwinQueryEngine` mediator.
* **Rule 2**: Ensure all numeric values are serialized to native float/int types inside serializers.
