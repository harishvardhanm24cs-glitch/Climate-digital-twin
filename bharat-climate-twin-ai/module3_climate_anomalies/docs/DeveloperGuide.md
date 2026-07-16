# Module 3 Developer Guide: Climate Anomaly Engine

This guide is for developers maintaining or adding indices to the Climate Anomaly Engine.

## Adding a New Anomaly Diagnostic

To add a new indicator:

1. **Locate the correct calculator**:
   - For rainfall deviations or z-scores, use [`rainfall_anomalies.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_climate_anomalies/backend/rainfall_anomalies.py).
   - For temperature stress or deviations, use [`temperature_anomalies.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_climate_anomalies/backend/temperature_anomalies.py).
2. **Add calculations**:
   - Add calculations inside the `compute` method and update the returned dict.
3. **Register the feature**:
   - Ensure the anomaly key is mapped inside [`anomaly_engine.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/module3_climate_anomalies/backend/anomaly_engine.py).
4. **Update tests**:
   - Add assertions inside [`tests/test_climate_anomalies.py`](file:///d:/Climate%2520digital%2520twin/bharat-climate-twin-ai/tests/test_climate_anomalies.py) to check the anomaly is successfully created.

## Database Sandbox Rules

* **Rule 1**: Never import SQLAlchemy session makers or query PostgreSQL databases from anomalies packages. Use the `TwinQueryEngine` mediator.
* **Rule 2**: Ensure all numeric values are serialized to native float/int types inside serializers.
