# Digital Twin State Engine Architecture & Strategy Framework

This document covers the architectural layout, Strategy design patterns, JSON state schemas, and forecasting capabilities of the **Digital Twin State Engine (Version 1)** implemented in **Phase 2A - Step 8**.

---

## 1. Overview

The State Engine forms the core foundation of the Bharat Climate Twin AI platform. It aggregates physical spatial observations, manages localized historical timelines, and acts as the central orchestrator for projecting future climate trajectories.

```mermaid
graph TD
    A[(PostgreSQL / PostGIS Database)] -->|Query Service| B[DigitalTwinStateEngine]
    B -->|Serialize| C[(current_state.json)]
    B -->|Serialize| D[(historical_state.json)]
    
    subgraph Strategy Pattern - AI Forecast Layers
        E[AIPredictionLayer Interface]
        F[BaselinePersistencePrediction] --> E
        G[Future LSTM Predictor] --> E
        H[Future CNN Spatial Downscaler] --> E
    end
    
    B -->|Register Strategy| E
    B -->|Run Forecast Simulation| E
    E -->|Output| I[(forecast_state.json)]
```

---

## 2. Pluggable AI Forecasting Strategy Pattern

To fulfill the requirements of attaching future AI models (e.g., deep neural networks, numerical weather prediction physics models) **without altering the core state engine code**, we utilize the **Strategy Design Pattern**.

### Core Components:
1. **[AIPredictionLayer](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/climate-twin-core/state-engine/prediction.py#L9)**: Abstract base class specifying the forecasting contract.
2. **[DigitalTwinStateEngine](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/climate-twin-core/state-engine/engine.py#L14)**: The context class that manages the active spatial states and coordinates simulation forecasts using registered prediction layers.

### Registration Protocol:
To plug in a new AI model, a developer inherits from `AIPredictionLayer`, implements the `predict` method, and registers it with the engine:
```python
from state_engine.engine import DigitalTwinStateEngine
from state_engine.prediction import AIPredictionLayer
import pandas as pd

# 1. Define custom AI model strategy
class CustomLSTMPredictor(AIPredictionLayer):
    def predict(self, current_state_df: pd.DataFrame, steps: int) -> pd.DataFrame:
        # Load weights, execute forward pass on neural net, and compile forecast
        print(f"LSTM predicting {steps} steps ahead...")
        # (Mock representation of returns)
        forecast_df = current_state_df.copy()
        forecast_df["forecast_step"] = 1
        return forecast_df

# 2. Register with State Engine
engine = DigitalTwinStateEngine()
engine.load_current_state("2026-06-05")

lstm_model = CustomLSTMPredictor()
engine.register_prediction_layer(lstm_model)

# 3. Execute forecast simulation
simulation_results = engine.run_forecast_simulation(steps=5)
```

---

## 3. State Schema JSON Models

The engine serializes current and historical states into highly structured JSON formats optimized for front-end rendering engines (such as MapLibre/Leaflet layers, globe visualizers, and chart widgets).

### A. Current State Snapshot: `current_state.json`
Represents the latest active state of the physical grid cells:
```json
{
    "meta": {
        "engine_version": "1.0",
        "compiled_at": "2026-06-24T16:42:52.588800Z",
        "snapshot_date": "2026-06-05",
        "total_grid_cells": 8
    },
    "grids": [
        {
            "grid_id": "IN_TN_G_1000_7825",
            "latitude": 10.0,
            "longitude": 78.25,
            "date": "2026-06-05",
            "rainfall_mm": 2.2793,
            "max_temp_c": 30.5440,
            "min_temp_c": 20.5502,
            "temp_range_c": 9.9937,
            "environmental_risk_score": 0.0,
            "geom_wkt": "SRID=4326;POINT(78.2500 10.0000)"
        }
    ]
}
```

### B. Historical State Timeline: `historical_state.json`
Represents the temporal trajectory of grid cells, grouped by date, enabling a client-side time-slider playback of monsoonal progression and extreme events:
```json
{
    "meta": {
        "engine_version": "1.0",
        "compiled_at": "2026-06-24T16:42:52.588800Z",
        "start_date": "2026-06-01",
        "end_date": "2026-06-10",
        "total_reporting_days": 10
    },
    "timeline": {
        "2026-06-01": [
            {
                "grid_id": "IN_TN_G_1300_8025",
                "latitude": 13.0,
                "longitude": 80.25,
                "rainfall_mm": 2.3402,
                "max_temp_c": 36.3919,
                "min_temp_c": 26.3946,
                "temp_range_c": 9.9973,
                "environmental_risk_score": 0.0
            }
        ]
    }
}
```
---

## 4. Module Execution & Reference
* **Core Engine**: [engine.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/climate-twin-core/state-engine/engine.py)
* **Prediction Strategy Classes**: [prediction.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/climate-twin-core/state-engine/prediction.py)
* **Pipeline Runner**: [run_state_engine.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/climate-twin-core/state-engine/run_state_engine.py)
* **Current State Output**: [current_state.json](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/data/processed/current_state.json)
* **Historical State Output**: [historical_state.json](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/data/processed/historical_state.json)
* **Forecast Simulation Output**: [forecast_state.json](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/data/processed/forecast_state.json)
