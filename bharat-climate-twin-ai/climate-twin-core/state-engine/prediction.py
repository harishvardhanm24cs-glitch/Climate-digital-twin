import pandas as pd
import numpy as np
from abc import ABC, abstractmethod
from typing import Dict, Any, List

# Setup logger
import logging
logger = logging.getLogger("climate_data_pipeline")


class AIPredictionLayer(ABC):
    """
    Abstract base class defining the Strategy contract for pluggable AI forecast models.
    Any future prediction engine (e.g. LSTM, CNN, linear regression) must implement this.
    """

    @abstractmethod
    def predict(self, current_state_df: pd.DataFrame, steps: int) -> pd.DataFrame:
        """
        Takes the current gridded climate state snapshot and forecasts the next `steps` days.
        Returns a DataFrame with columns:
        ['grid_id', 'date', 'latitude', 'longitude', 'rainfall', 'max_temperature', 'min_temperature', 
         'temperature_range', 'risk_score', 'forecast_step']
        """
        pass


class BaselinePersistencePrediction(AIPredictionLayer):
    """
    Baseline implementation of AIPredictionLayer that uses historical persistence.
    Projects future weather state by propagating the current state forward,
    adding climatological random walk noise and updating derived features.
    """

    def __init__(self, temp_noise_std: float = 0.5, rain_noise_std: float = 1.5):
        self.temp_noise_std = temp_noise_std
        self.rain_noise_std = rain_noise_std

    def predict(self, current_state_df: pd.DataFrame, steps: int) -> pd.DataFrame:
        logger.info(f"Executing baseline persistence forecast simulation for {steps} steps.")
        
        if current_state_df.empty:
            return pd.DataFrame()

        forecast_records = []
        np.random.seed(42)  # For reproducible simulation forecasts

        # Loop through each spatial grid cell
        for _, row in current_state_df.iterrows():
            grid_id = row["grid_id"]
            lat = row["latitude"]
            lon = row["longitude"]
            base_date = pd.to_datetime(row["date"])
            
            last_rain = row["rainfall"]
            last_max_t = row["max_temperature"]
            last_min_t = row["min_temperature"]
            last_risk = row["risk_score"]

            for step in range(1, steps + 1):
                # Offset date
                forecast_date = (base_date + pd.Timedelta(days=step)).strftime("%Y-%m-%d")
                
                # Apply random walk noise to simulate minor environmental fluctuation
                rain_delta = np.random.normal(0, self.rain_noise_std)
                max_t_delta = np.random.normal(0, self.temp_noise_std)
                min_t_delta = np.random.normal(0, self.temp_noise_std * 0.7)

                new_rain = max(0.0, last_rain + rain_delta)
                new_max_t = last_max_t + max_t_delta
                new_min_t = last_min_t + min_t_delta
                
                # Cap temperatures to climatological realities
                new_max_t = np.clip(new_max_t, 10.0, 50.0)
                new_min_t = np.clip(new_min_t, 0.0, 35.0)

                new_range = new_max_t - new_min_t
                
                # Risk score drifts slightly based on temperature and rain increases
                # Maintain the same baseline risk with slight drift
                new_risk = max(0.0, last_risk + np.random.normal(0, 0.1))

                forecast_records.append({
                    "grid_id": grid_id,
                    "date": forecast_date,
                    "latitude": lat,
                    "longitude": lon,
                    "rainfall": new_rain,
                    "max_temperature": new_max_t,
                    "min_temperature": new_min_t,
                    "temperature_range": new_range,
                    "risk_score": new_risk,
                    "forecast_step": step
                })
                
                # Update last variables for the next recursive step
                last_rain = new_rain
                last_max_t = new_max_t
                last_min_t = new_min_t
                last_risk = new_risk

        return pd.DataFrame(forecast_records)
