# Bharat Climate Twin AI - Advanced Climate Feature Engineering

This document describes the design and formulation of the **Advanced Climate Feature Engineering Layer** within the Climate Intelligence module. 

This layer processes chronological Digital Twin states to extract rolling statistics, seasonal attributes, anomaly scores, and environmental indices, compiling them into tabular datasets suitable for machine learning training (e.g. PyTorch monsoonal forecasts).

The feature engineering logic is implemented in [feature_engineer.py](file:///d:/Climate%20digital%20twin/bharat-climate-twin-ai/ai_engine/intelligence/feature_engineer.py).

---

## 15-Feature Specifications

The engine computes 15 distinct spatial, temporal, and climate variables for every grid cell observation date:

### 1. Temperature Range (`temperature_range`)
*   **Formula**: $T_{\text{range}} = T_{\text{max}} - T_{\text{min}}$
*   **Description**: Daily temperature oscillation, which serves as a proxy for regional diurnal stability.

### 2. 7-Day Rainfall Rolling Average (`rainfall_7day_avg`)
*   **Formula**: $\frac{1}{7}\sum_{i=0}^{6} P_{t-i}$ where $P_t$ is the daily rainfall snapshot.
*   **Description**: Short-term cumulative precipitation indicating recent dampness.

### 3. 30-Day Rainfall Rolling Average (`rainfall_30day_avg`)
*   **Formula**: $\frac{1}{30}\sum_{i=0}^{29} P_{t-i}$
*   **Description**: Long-term precipitation baseline representing soil moisture accumulation.

### 4. 7-Day Temperature Rolling Average (`temperature_7day_avg`)
*   **Formula**: $\frac{1}{7}\sum_{i=0}^{6} T_{\text{max}, t-i}$
*   **Description**: Short-term warmth baseline.

### 5. 30-Day Temperature Rolling Average (`temperature_30day_avg`)
*   **Formula**: $\frac{1}{30}\sum_{i=0}^{29} T_{\text{max}, t-i}$
*   **Description**: Long-term baseline representing regional season heat patterns.

### 6. Running Monthly Rainfall (`monthly_rainfall`)
*   **Formula**: $\sum P_i$ for all dates $i$ belonging to the current calendar month.
*   **Description**: Running monthly total, helpful for matching regional seasonal rainfall curves.

### 7. Running Monthly Temperature (`monthly_temperature`)
*   **Formula**: Mean $T_{\text{max}}$ for all dates belonging to the current calendar month.
*   **Description**: Tracks the monthly mean temperature progression.

### 8. Rainfall Trend (`rainfall_trend`)
*   **Formula**: $R_{\text{7d\_avg}} - R_{\text{30d\_avg}}$
*   **Description**: Positive values indicate increasing rainfall intensity; negative values denote drying periods.

### 9. Temperature Trend (`temperature_trend`)
*   **Formula**: $T_{\text{7d\_avg}} - T_{\text{30d\_avg}}$
*   **Description**: Indicates rapid heating (positive) or cooling (negative) relative to the monthly average.

### 10. Heatwave Index (`heatwave_index`)
*   **Formula**: Max length of consecutive days in the past 30 days where $T_{\text{max}} \ge 40.0^\circ\text{C}$.
*   **Description**: Measures prolonged extreme heat stress periods.

### 11. Drought Index (`drought_index`)
*   **Formula**: $\max\left(0.0, 1.0 - \frac{R_{\text{30d\_avg}}}{10.0}\right)$
*   **Description**: Standardized deficit index ranging from `0.0` (wet/normal) to `1.0` (extremely dry).

### 12. Climate Anomaly Score (`climate_anomaly`)
*   **Formula**: $\frac{|T_{\text{max}} - T_{\text{30d\_avg}}|}{3.0} + \frac{|P_t - R_{\text{30d\_avg}}|}{15.0}$
*   **Description**: Combined absolute z-score deviation indexing severe temperature and rainfall abnormalities.

### 13. Season (`season`)
*   **Classification**: Maps observation month to the standard Meteorological Department seasons of India:
    *   `Winter`: December, January, February
    *   `Summer`: March, April, May
    *   `Monsoon`: June, July, August, September
    *   `Post-Monsoon`: October, November

### 14. Month (`month`)
*   **Values**: Calendar month index `[1 - 12]`.

### 15. Day of Year (`day_of_year`)
*   **Values**: Julian day of year index `[1 - 366]` representing annual seasonality.

---

## CSV Dataset Schema (`climate_features.csv`)

The generated dataset is exported to `climate_features.csv` at the project root. It compiles features in a tabular layout:

| Header Name | Python Data Type | Example Value | Description |
| :--- | :--- | :--- | :--- |
| `grid_id` | `str` | `TN_GRID_000001` | Unique grid cell ID |
| `date` | `str` | `2026-06-25` | Observation date (ISO-8601) |
| `temperature_range` | `float` | `11.5` | Diurnal temperature range (°C) |
| `rainfall_7day_avg` | `float` | `12.35` | 7-day average rainfall (mm) |
| `rainfall_30day_avg` | `float` | `8.42` | 30-day average rainfall (mm) |
| `temperature_7day_avg` | `float` | `33.2` | 7-day average max temperature (°C) |
| `temperature_30day_avg` | `float` | `31.85` | 30-day average max temperature (°C) |
| `monthly_rainfall` | `float` | `145.5` | Calendar month rainfall total (mm) |
| `monthly_temperature` | `float` | `32.4` | Calendar month average temperature (°C) |
| `rainfall_trend` | `float` | `3.93` | Short vs long-term rainfall trend (mm) |
| `temperature_trend` | `float` | `1.35` | Short vs long-term temperature trend (°C) |
| `heatwave_index` | `int` | `4` | Consecutive days above 40°C in past 30 days |
| `drought_index` | `float` | `0.158` | Normalized cumulative drought deficit index |
| `climate_anomaly` | `float` | `1.245` | Combined climate z-score anomaly deviation |
| `season` | `str` | `Monsoon` | Meteorological season classification |
| `month` | `int` | `6` | Month integer index |
| `day_of_year` | `int` | `176` | Day of year index |

---

## Code Reference Example

Below is a representative snippet of how this engine is called to refresh features and compile the training database:

```python
from backend.database.database import SessionLocal
from climate_twin_core.state_engine.state_repository import StateRepository
from ai_engine.intelligence.feature_engineer import ClimateFeatureEngineer

db = SessionLocal()
try:
    # Initialize repository and engineer
    state_repo = StateRepository(db)
    feat_engineer = ClimateFeatureEngineer(state_repo)

    # Compile dataset for a target date
    target_date = datetime.date(2023, 9, 4)
    feat_engineer.generate_features_csv(
        target_date=target_date,
        output_path="climate_features.csv"
    )
finally:
    db.close()
```
