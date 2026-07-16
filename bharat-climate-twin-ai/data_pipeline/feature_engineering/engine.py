import os
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
import logging

# Logger setup
logger = logging.getLogger("climate_data_pipeline")


class ClimateFeatureEngine:
    """
    Production-grade Climate Feature Engineering Engine.
    Computes climatological features (ranges, rolling averages, monthly summaries,
    anomaly scores, heatwave and drought indicators) from master climate records.
    """

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        # Regional centroid coordinate mappings (latitude, longitude)
        self.region_map = {
            (32.0, 78.0): "himalayas",
            (26.0, 80.0): "ganges_plains",
            (16.0, 76.0): "deccan"
        }

    def _get_region_name(self, lat: float, lon: float) -> str:
        """
        Identifies region based on coordinates, matching the closest known centroid.
        """
        for coords, name in self.region_map.items():
            if np.isclose(lat, coords[0], atol=0.1) and np.isclose(lon, coords[1], atol=0.1):
                return name
        return "plains"  # Default fallback to plains behavior

    def compute_temp_range(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Computes Daily Temperature Range (DTR): max_temperature - min_temperature.
        """
        logger.info("Computing daily temperature range (max_temperature - min_temperature)")
        df = df.copy()
        
        if "max_temperature" in df.columns and "min_temperature" in df.columns:
            df["temp_range"] = df["max_temperature"] - df["min_temperature"]
            
            # Identify any physically impossible negative ranges
            neg_mask = df["temp_range"] < 0
            if neg_mask.any():
                logger.warning(f"Detected {neg_mask.sum()} negative temperature ranges. Applying absolute value.")
                df["temp_range"] = df["temp_range"].abs()
        else:
            raise KeyError("Missing required columns: 'max_temperature' and/or 'min_temperature'.")
            
        return df

    def compute_rolling_averages(self, df: pd.DataFrame, windows: List[int] = None) -> pd.DataFrame:
        """
        Computes rolling averages for rainfall and temperature parameters per spatial grid coordinate.
        Assumes sorted chronologically.
        """
        windows = windows or [7, 30]
        logger.info(f"Computing rolling averages for windows: {windows} days")
        df = df.copy()

        # Ensure sorted chronologically per spatial grid coordinates
        df = df.sort_values(by=["latitude", "longitude", "date"]).reset_index(drop=True)

        # Calculate daily mean temperature for temp rolling window calculations
        df["temp_mean"] = (df["max_temperature"] + df["min_temperature"]) / 2.0

        for w in windows:
            # 1. Rainfall rolling average
            col_rain = f"rainfall_roll_avg_{w}d"
            df[col_rain] = df.groupby(["latitude", "longitude"])["rainfall"].transform(
                lambda x: x.rolling(window=w, min_periods=1).mean()
            )
            
            # 2. Temperature rolling average (on daily mean temp)
            col_temp = f"temp_roll_avg_{w}d"
            df[col_temp] = df.groupby(["latitude", "longitude"])["temp_mean"].transform(
                lambda x: x.rolling(window=w, min_periods=1).mean()
            )

            # Extra: Rolling max & min temp averages for advanced simulation utility
            col_max_temp = f"max_temp_roll_avg_{w}d"
            df[col_max_temp] = df.groupby(["latitude", "longitude"])["max_temperature"].transform(
                lambda x: x.rolling(window=w, min_periods=1).mean()
            )
            col_min_temp = f"min_temp_roll_avg_{w}d"
            df[col_min_temp] = df.groupby(["latitude", "longitude"])["min_temperature"].transform(
                lambda x: x.rolling(window=w, min_periods=1).mean()
            )

        # Clean up temp_mean temporary column if not explicitly requested
        df = df.drop(columns=["temp_mean"])
        return df

    def compute_monthly_aggregates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Computes monthly cumulative rainfall and monthly average temperature,
        and merges them back into the daily dataset.
        """
        logger.info("Computing and merging monthly aggregates (total rainfall, average temperature)")
        df = df.copy()

        # Standardise date type
        df["date_dt"] = pd.to_datetime(df["date"])
        df["year"] = df["date_dt"].dt.year
        df["month"] = df["date_dt"].dt.month
        df["temp_mean"] = (df["max_temperature"] + df["min_temperature"]) / 2.0

        # Group and calculate monthly sums/means
        monthly_grp = df.groupby(["latitude", "longitude", "year", "month"]).agg(
            monthly_rainfall_total=("rainfall", "sum"),
            monthly_temp_avg=("temp_mean", "mean")
        ).reset_index()

        # Merge aggregates back to daily dataframe
        df = pd.merge(
            df, 
            monthly_grp, 
            on=["latitude", "longitude", "year", "month"], 
            how="left"
        )

        # Drop temporary columns
        df = df.drop(columns=["date_dt", "year", "month", "temp_mean"])
        return df

    def compute_anomaly_scores(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Computes the Climate Anomaly Score:
        Anomaly Score = |(Tmax - mean(Tmax)) / std(Tmax)| + |(Rain - mean(Rain)) / std(Rain)|
        computed relative to regional/coordinate history.
        """
        logger.info("Computing standardized Climate Anomaly Scores")
        df = df.copy()

        # Standardized anomaly calculation helper
        def z_score(series: pd.Series) -> pd.Series:
            mean_val = series.mean()
            std_val = series.std()
            if pd.isna(std_val) or std_val < 1e-6:
                return pd.Series(0.0, index=series.index)
            return (series - mean_val) / std_val

        # Compute z-scores grouped by coordinates
        max_temp_z = df.groupby(["latitude", "longitude"])["max_temperature"].transform(z_score)
        rain_z = df.groupby(["latitude", "longitude"])["rainfall"].transform(z_score)

        # Sum of absolute standardized anomalies
        df["climate_anomaly_score"] = max_temp_z.abs() + rain_z.abs()
        return df

    def compute_heatwave_indicator(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Evaluates regional Heatwave Indicator:
        - Himalayas (Hills): max temperature >= 30.0 C
        - Deccan & Ganges Plains (Plains): max temperature >= 40.0 C
        """
        logger.info("Evaluating regional Heatwave Indicators")
        df = df.copy()

        # Map each row to region name
        regions = df.apply(lambda row: self._get_region_name(row["latitude"], row["longitude"]), axis=1)

        # Evaluate heatwave conditions
        heatwave_conditions = (
            ((regions == "himalayas") & (df["max_temperature"] >= 30.0)) |
            ((regions != "himalayas") & (df["max_temperature"] >= 40.0))
        )

        df["heatwave_indicator"] = heatwave_conditions.astype(int)
        return df

    def compute_drought_indicator(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Evaluates Drought Indicator:
        - Active if the 30-day rolling rainfall average drops below 10.0 mm.
        """
        logger.info("Evaluating Drought Indicators based on 30-day rolling rainfall average")
        df = df.copy()

        roll_rain_col = "rainfall_roll_avg_30d"
        if roll_rain_col not in df.columns:
            # Generate on the fly if missing
            logger.warning(f"Required rolling average '{roll_rain_col}' not found. Generating on the fly.")
            df = self.compute_rolling_averages(df, windows=[30])

        df["drought_indicator"] = (df[roll_rain_col] < 10.0).astype(int)
        return df

    def run_pipeline(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Executes all feature engineering transformations sequentially.
        """
        logger.info("Running Climate Feature Engineering Pipeline")
        
        # Verify required input columns
        required_cols = ["date", "latitude", "longitude", "rainfall", "max_temperature", "min_temperature"]
        for col in required_cols:
            if col not in df.columns:
                raise KeyError(f"Required input column '{col}' is missing from the master climate dataset.")

        df_features = df.copy()
        
        # 1. Daily Temperature Range
        df_features = self.compute_temp_range(df_features)
        
        # 2. Rolling Averages
        windows = self.config.get("features", {}).get("rolling_windows", [7, 30])
        df_features = self.compute_rolling_averages(df_features, windows=windows)
        
        # 3. Monthly Aggregates
        df_features = self.compute_monthly_aggregates(df_features)
        
        # 4. Climate Anomaly Scores
        df_features = self.compute_anomaly_scores(df_features)
        
        # 5. Heatwave Indicators
        df_features = self.compute_heatwave_indicator(df_features)
        
        # 6. Drought Indicators
        df_features = self.compute_drought_indicator(df_features)
        
        logger.info(f"Feature engineering pipeline run complete. Output columns: {list(df_features.columns)}")
        return df_features
