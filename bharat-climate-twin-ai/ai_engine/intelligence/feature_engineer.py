import datetime
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional
from sqlalchemy.orm import Session

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_repository import StateRepository

class ClimateFeatureEngineer:
    """
    Advanced feature engineering layer for the Climate Intelligence Engine.
    Processes historical grid state timelines to compute trends, seasonal metrics, and climate indices.
    """
    def __init__(self, state_repo: StateRepository):
        self.state_repo = state_repo

    def calculate_season(self, obs_date: datetime.date) -> str:
        """
        Maps a date to the standard Indian meteorological seasons:
        - Winter: Dec, Jan, Feb
        - Summer: Mar, Apr, May
        - Monsoon: Jun, Jul, Aug, Sep
        - Post-Monsoon: Oct, Nov
        """
        m = obs_date.month
        if m in (12, 1, 2):
            return "Winter"
        elif m in (3, 4, 5):
            return "Summer"
        elif m in (6, 7, 8, 9):
            return "Monsoon"
        else:
            return "Post-Monsoon"

    def compute_rolling_averages(self, history: List[StateSnapshot]) -> Tuple[float, float, float, float]:
        """
        Computes 7-day and 30-day rolling averages for rainfall and temperature.
        Handles None values gracefully.
        """
        if not history:
            return 0.0, 0.0, 0.0, 0.0

        # Sort history by timestamp ascending
        sorted_hist = sorted(history, key=lambda x: x.timestamp)
        
        # 7-day subset (most recent 7 snapshots)
        recent_7 = sorted_hist[-7:]
        rain_7 = [s.rainfall for s in recent_7 if s.rainfall is not None]
        temp_7 = [s.max_temperature for s in recent_7 if s.max_temperature is not None]
        
        rain_7d_avg = round(sum(rain_7) / len(rain_7), 2) if rain_7 else 0.0
        temp_7d_avg = round(sum(temp_7) / len(temp_7), 2) if temp_7 else 0.0

        # 30-day subset
        recent_30 = sorted_hist[-30:]
        rain_30 = [s.rainfall for s in recent_30 if s.rainfall is not None]
        temp_30 = [s.max_temperature for s in recent_30 if s.max_temperature is not None]
        
        rain_30d_avg = round(sum(rain_30) / len(rain_30), 2) if rain_30 else 0.0
        temp_30d_avg = round(sum(temp_30) / len(temp_30), 2) if temp_30 else 0.0

        return rain_7d_avg, rain_30d_avg, temp_7d_avg, temp_30d_avg

    def compute_monthly_metrics(self, history: List[StateSnapshot], target_date: datetime.date) -> Tuple[float, float]:
        """
        Computes the running monthly total rainfall and average maximum temperature
        for the current calendar month up to the target date.
        """
        target_year = target_date.year
        target_month = target_date.month

        # Filter history to items in same year and month
        monthly_snaps = [
            s for s in history
            if s.timestamp.year == target_year and s.timestamp.month == target_month
        ]

        if not monthly_snaps:
            return 0.0, 0.0

        rain_vals = [s.rainfall for s in monthly_snaps if s.rainfall is not None]
        temp_vals = [s.max_temperature for s in monthly_snaps if s.max_temperature is not None]

        monthly_rainfall = round(sum(rain_vals), 2) if rain_vals else 0.0
        monthly_temperature = round(sum(temp_vals) / len(temp_vals), 2) if temp_vals else 0.0

        return monthly_rainfall, monthly_temperature

    def compute_heatwave_index(self, history: List[StateSnapshot]) -> int:
        """
        Computes heatwave index defined as the maximum length of consecutive days 
        with max_temperature >= 40.0°C within the past 30 days.
        """
        if not history:
            return 0

        # Sort history by timestamp ascending
        sorted_hist = sorted(history, key=lambda x: x.timestamp)[-30:]

        max_consecutive = 0
        current_consecutive = 0

        for snap in sorted_hist:
            t = snap.max_temperature
            if t is not None and t >= 40.0:
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0

        return max_consecutive

    def compute_drought_index(self, rain_30d: float) -> float:
        """
        Computes drought index based on 30-day rainfall cumulative deficit.
        Formula: max(0.0, 1.0 - (rainfall_30day_avg / 10.0)), capped with floor 0.0.
        """
        return round(max(0.0, 1.0 - (rain_30d / 10.0)), 4)

    def compute_anomaly_score(self, snap: StateSnapshot, rain_30d: float, temp_30d: float) -> float:
        """
        Computes a combined deviation score for temperature and rainfall.
        Formula: (abs(max_temp - temp_30d_avg) / 3.0) + (abs(rainfall - rain_30d_avg) / 15.0).
        """
        max_t = snap.max_temperature if snap.max_temperature is not None else 0.0
        rain = snap.rainfall if snap.rainfall is not None else 0.0

        temp_dev = abs(max_t - temp_30d) / 3.0
        rain_dev = abs(rain - rain_30d) / 15.0
        
        return round(temp_dev + rain_dev, 4)

    def engineer_grid_features(self, snap: StateSnapshot, history: List[StateSnapshot]) -> Dict[str, Any]:
        """
        Orchestrates advanced feature engineering calculations to compile 15 features 
        for a single grid snapshot using its historical timeline.
        """
        obs_date = snap.timestamp.date()

        # 1. Temperature range
        max_t = snap.max_temperature if snap.max_temperature is not None else 0.0
        min_t = snap.min_temperature if snap.min_temperature is not None else 0.0
        temperature_range = round(max_t - min_t, 2)

        # 2-5. Rolling metrics
        rain_7d_avg, rain_30d_avg, temp_7d_avg, temp_30d_avg = self.compute_rolling_averages(history)

        # 6-7. Calendar month metrics
        monthly_rainfall, monthly_temperature = self.compute_monthly_metrics(history, obs_date)

        # 8-9. Trends (difference between short-term and long-term averages)
        rainfall_trend = round(rain_7d_avg - rain_30d_avg, 2)
        temperature_trend = round(temp_7d_avg - temp_30d_avg, 2)

        # 10. Heatwave index
        heatwave_index = self.compute_heatwave_index(history)

        # 11. Drought index
        drought_index = self.compute_drought_index(rain_30d_avg)

        # 12. Climate anomaly score
        climate_anomaly = self.compute_anomaly_score(snap, rain_30d_avg, temp_30d_avg)

        # 13. Season
        season = self.calculate_season(obs_date)

        # 14. Month
        month = obs_date.month

        # 15. Day of Year
        day_of_year = obs_date.timetuple().tm_yday

        return {
            "grid_id": snap.grid_id,
            "date": obs_date.isoformat(),
            "temperature_range": temperature_range,
            "rainfall_7day_avg": rain_7d_avg,
            "rainfall_30day_avg": rain_30d_avg,
            "temperature_7day_avg": temp_7d_avg,
            "temperature_30day_avg": temp_30d_avg,
            "monthly_rainfall": monthly_rainfall,
            "monthly_temperature": monthly_temperature,
            "rainfall_trend": rainfall_trend,
            "temperature_trend": temperature_trend,
            "heatwave_index": heatwave_index,
            "drought_index": drought_index,
            "climate_anomaly": climate_anomaly,
            "season": season,
            "month": month,
            "day_of_year": day_of_year
        }

    def generate_features_csv(self, target_date: datetime.date, output_path: str = "climate_features.csv"):
        """
        Orchestrates features generation across all grid cells for a target date
        and writes the tabular dataset to a CSV file.
        """
        # Fetch active snapshots
        snapshots = self.state_repo.get_latest_state(target_date)
        if not snapshots:
            raise ValueError(f"No grid cell snapshots found in database for date {target_date}")

        rows = []
        for snap in snapshots:
            # Query history for past 30 days
            start_history = target_date - datetime.timedelta(days=30)
            history = self.state_repo.get_historical_state(snap.grid_id, start_history, target_date)
            
            # Engineer features
            feats = self.engineer_grid_features(snap, history)
            rows.append(feats)

        # Build DataFrame and save to CSV
        df = pd.DataFrame(rows)
        df.to_csv(output_path, index=False)
        return output_path
