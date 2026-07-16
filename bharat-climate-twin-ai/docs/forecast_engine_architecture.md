# Bharat Climate Twin AI - AI Forecast Engine Architecture

This document describes the design, layers, and configuration-driven workflows of the **AI Forecast Engine** implemented in the Climate Intelligence layer.

The engine provides unified training and inference execution boundaries for Random Forest, XGBoost, LSTM, GRU, and Transformer neural networks. It generates forecasts for rainfall, maximum temperature, and minimum temperature over $1$-day, $3$-day, $7$-day, and $30$-day horizons.

---

## 1. Engine Architecture Overview

```mermaid
graph TD
    Config[Forecast Configuration] -->|Injects model_type & dimensions| Engine[AIForecastEngine]
    GridState[Advanced Climate Features] -->|Features dictionary| Engine
    
    Engine -->|Model selection| Selector{Model Selector}
    Selector -->|random_forest| RF[RandomForestRegressor]
    Selector -->|xgboost| XGB[XGBRegressor]
    Selector -->|lstm| LSTM[LSTMForecastModel nn.Module]
    Selector -->|gru| GRU[GRUForecastModel nn.Module]
    Selector -->|transformer| Trans[TransformerForecastModel nn.Module]
    
    Engine -->|Inference / Trend Deficits Fallback| Forecaster[Predictions Generator]
    Forecaster -->|Predict horizons: 1, 3, 7, 30 days| Output[Forecast Predictions]
    Output -->|JSON Serializer| JsonFile[forecast_predictions.json]
    Output -->|Pandas Exporter| CsvFile[forecast_predictions.csv]
```

### Modules
1. **Forecast Engine** ([forecast_engine.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/ai_engine/prediction/forecast_engine.py)): Defines PyTorch models, configuration initializers, trend fallback execution, and prediction outputs.
2. **Prediction Subpackage** ([__init__.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/ai_engine/prediction/__init__.py)): Exports the forecast module.

---

## 2. Model Implementations

### A. Deep Learning PyTorch Models
The deep learning models process sequential inputs shaped `(batch_size, seq_len, input_dim)` and output flat tensors of size `(output_dim,)` (corresponding to 3 target variables * 4 prediction horizons = 12 nodes):

#### 1. Long Short-Term Memory (LSTM)
*   **Class**: `LSTMForecastModel`
*   **Network Layering**: 
    *   `nn.LSTM` (input_dim=18, hidden_dim=32, num_layers=2)
    *   `nn.Linear` fully connected mapping hidden nodes to 12 output horizons.

#### 2. Gated Recurrent Unit (GRU)
*   **Class**: `GRUForecastModel`
*   **Network Layering**: 
    *   `nn.GRU` (input_dim=18, hidden_dim=32, num_layers=2)
    *   `nn.Linear` fully connected output layer.

#### 3. Transformer Encoder
*   **Class**: `TransformerForecastModel`
*   **Network Layering**: 
    *   `nn.Linear` input projection layer (scales input from 18 to 32 dimensions).
    *   `nn.TransformerEncoderLayer` self-attention layer (hidden_dim=32, heads=4, dim_feedforward=64) preserving batch boundaries.
    *   `nn.TransformerEncoder` stack of 2 attention layers.
    *   `nn.Linear` projection mapping the final step output to the 12 prediction nodes.

### B. Machine Learning Models
*   **Random Forest**: Utilizes scikit-learn `RandomForestRegressor` with 100 decision trees.
*   **XGBoost**: Utilizes `xgboost.XGBRegressor` boosting regression trees.

---

## 3. Storage Serialization Schema

The generated predictions are stored under `state_history/predictions/forecast_predictions.json` and a consolidated `forecast_predictions.csv` at the root folder:

### CSV Prediction Header Layout
| Header Name | Python Data Type | Example Value | Description |
| :--- | :--- | :--- | :--- |
| `grid_id` | `str` | `TN_GRID_000001` | Unique grid cell ID |
| `base_date` | `str` | `2026-06-25` | Date the prediction was generated (ISO) |
| `horizon_days` | `int` | `7` | Horizon offset in days (1, 3, 7, 30) |
| `target_date` | `str` | `2026-07-02` | Projected target calendar date (ISO) |
| `predicted_rainfall` | `float` | `14.25` | Predicted rainfall total (mm) |
| `predicted_max_temperature` | `float` | `33.5` | Predicted maximum daily temperature (°C) |
| `predicted_min_temperature` | `float` | `23.8` | Predicted minimum daily temperature (°C) |

---

## 4. Code Execution Integration

The forecast engine is instantiated and run as follows:

```python
import datetime
from ai_engine.prediction.forecast_engine import AIForecastEngine

# 1. Config selection
config = {
    "model_type": "lstm",
    "weights_path": "ai-engine/weights/",
    "target_variables": ["rainfall", "max_temperature", "min_temperature"],
    "prediction_horizons": [1, 3, 7, 30],
    "input_dim": 18,
    "hidden_dim": 32
}

# 2. Initialize engine
forecast_engine = AIForecastEngine(config)

# 3. Generate grid forecast
base_date = datetime.date(2023, 10, 3)
grid_id = "TN_GRID_000001"
features = {
    "rainfall": 10.0, "max_temperature": 32.5, "min_temperature": 22.5,
    "rainfall_trend": 1.5, "temperature_trend": 0.5, "season": "Monsoon"
}

grid_predictions = forecast_engine.run_forecast(grid_id, features, base_date)

# 4. Store consolidated predictions
forecast_engine.store_predictions(grid_predictions)
```
