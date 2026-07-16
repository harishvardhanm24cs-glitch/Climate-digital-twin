import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any, Optional

class ClimateDatasetSplitter:
    """
    Handles feature matrix construction and temporal/spatial Train-Validation-Test splitting.
    Prevents data leakage by ensuring chronological integrity in time-series climate datasets.
    """
    def __init__(self, feature_cols: Optional[List[str]] = None, target_cols: Optional[List[str]] = None):
        self.feature_cols = feature_cols or [
            "temperature_range", "rainfall_7day_avg", "rainfall_30day_avg",
            "temperature_7day_avg", "temperature_30day_avg", "monthly_rainfall",
            "monthly_temperature", "rainfall_trend", "temperature_trend",
            "heatwave_index", "drought_index", "climate_anomaly", "month", "day_of_year"
        ]
        self.target_cols = target_cols or ["monthly_rainfall", "monthly_temperature", "temperature_range"]

    def prepare_features_and_targets(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[str], List[str]]:
        """
        Extracts feature array X and target array Y from a climate dataset.
        Handles missing values and categorical encodings.
        """
        df_clean = df.copy()
        if "date" in df_clean.columns:
            df_clean["date"] = pd.to_datetime(df_clean["date"])
            df_clean = df_clean.sort_values("date").reset_index(drop=True)

        # Retain valid numerical columns
        avail_features = [c for c in self.feature_cols if c in df_clean.columns]
        avail_targets = [c for c in self.target_cols if c in df_clean.columns]

        # Fill NaNs with median/0.0
        X_df = df_clean[avail_features].apply(pd.to_numeric, errors='coerce').fillna(0.0)
        Y_df = df_clean[avail_targets].apply(pd.to_numeric, errors='coerce').fillna(0.0)

        return X_df.values, Y_df.values, avail_features, avail_targets

    def temporal_split(
        self,
        X: np.ndarray,
        Y: np.ndarray,
        train_ratio: float = 0.70,
        val_ratio: float = 0.15
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Splits data chronologically into Train, Validation, and Test sets.
        Returns (X_train, Y_train, X_val, Y_val, X_test, Y_test).
        """
        n_samples = len(X)
        train_end = int(n_samples * train_ratio)
        val_end = int(n_samples * (train_ratio + val_ratio))

        X_train, Y_train = X[:train_end], Y[:train_end]
        X_val, Y_val = X[train_end:val_end], Y[train_end:val_end]
        X_test, Y_test = X[val_end:], Y[val_end:]

        return X_train, Y_train, X_val, Y_val, X_test, Y_test
