# Enterprise Climate Feature Engineering Specifications & Documentation

## Overview

Module Phase 2C.2 builds the primary AI Feature Engine for the Bharat Climate Twin system. It converts physical grid observations into 40+ structured features categorized into 6 specialized domains:

1. **Rolling & Climate Features**: `temperature_range`, `rainfall_3d/7d/30d_avg`, `temp_3d/7d/30d_avg`, `rainfall_trend`, `moving_std_temp`, `rainfall_persistence`.
2. **Climate Intelligence Indices**: `heatwave_index` ($\max(0, \frac{T_{\max}-38}{7})$), `drought_index`, `flood_potential_index`, `temperature_stress_index`.
3. **Climate Calendar Features**: `season`, `monsoon_phase`, `day_of_year`, `is_leap_year`.
4. **Spatial Features**: `grid_density`, `regional_mean_rainfall`, `latitude_bucket`, `spatial_cluster_id`.
5. **Climate Anomaly Features**: `z_score` ($\frac{T - \mu}{\sigma}$), `percent_difference`, `anomaly_severity`.
6. **Quality Features**: `confidence_score`, `data_freshness`, `quality_index`.

## Downstream AI Integration

The generated datasets (`ai_ready_dataset.csv` and `ai_ready_dataset.parquet`) serve as input matrices for PyTorch LSTM, GRU, Transformer, and XGBoost forecasting models.
