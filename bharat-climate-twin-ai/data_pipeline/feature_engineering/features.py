import pandas as pd
import numpy as np
from typing import List

# Logger setup
import logging
logger = logging.getLogger("climate_data_pipeline")


class FeatureEngineer:
    """
    Computes climatological features (Daily Temperature Range, Rolling Moving Averages,
    and Monthly Cumulative Rainfall).
    """

    @staticmethod
    def compute_daily_temp_range(df: pd.DataFrame) -> pd.DataFrame:
        """
        Derives Daily Temperature Range (DTR): max_temp - min_temp.
        """
        logger.info("Computing Daily Temperature Range (DTR)")
        df = df.copy()
        
        if "max_temp" in df.columns and "min_temp" in df.columns:
            df["temp_range"] = df["max_temp"] - df["min_temp"]
            # Fix negative ranges if any (should not occur if min < max)
            neg_ranges = df["temp_range"] < 0
            if neg_ranges.any():
                logger.warning(f"Detected {neg_ranges.sum()} negative temperature ranges. Standardising to absolute range.")
                df["temp_range"] = df["temp_range"].abs()
        else:
            logger.warning("Temperature columns missing. DTR calculation skipped.")
            df["temp_range"] = np.nan
            
        return df

    @staticmethod
    def compute_rolling_averages(df: pd.DataFrame, windows: List[int]) -> pd.DataFrame:
        """
        Computes rolling averages for rainfall and temperature parameters per region.
        """
        logger.info(f"Computing rolling averages for windows: {windows} days")
        df = df.copy()
        
        # Sort to ensure rolling window moves chronologically
        df = df.sort_values(by=["region", "date"]).reset_index(drop=True)
        
        for w in windows:
            # 1. Rolling rainfall average
            if "rainfall" in df.columns:
                col_name = f"rainfall_roll_avg_{w}d"
                df[col_name] = df.groupby("region")["rainfall"].transform(
                    lambda x: x.rolling(window=w, min_periods=1).mean()
                )
            
            # 2. Rolling max temperature average
            if "max_temp" in df.columns:
                col_name = f"max_temp_roll_avg_{w}d"
                df[col_name] = df.groupby("region")["max_temp"].transform(
                    lambda x: x.rolling(window=w, min_periods=1).mean()
                )

        return df

    @staticmethod
    def compute_monthly_summaries(df: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregates cumulative rainfall per region on a monthly scale.
        Returns a separate summarized monthly DataFrame.
        """
        logger.info("Generating monthly cumulative rainfall summaries")
        df_copy = df.copy()
        
        if "rainfall" not in df_copy.columns:
            logger.warning("Rainfall column missing. Monthly summary generation aborted.")
            return pd.DataFrame()
            
        # Convert date to datetime to extract year-month
        df_copy["datetime"] = pd.to_datetime(df_copy["date"])
        df_copy["year"] = df_copy["datetime"].dt.year
        df_copy["month"] = df_copy["datetime"].dt.month
        
        # Group and sum
        monthly_summary = df_copy.groupby(["region", "year", "month"], as_index=False).agg({
            "rainfall": ["sum", "mean", "max"],
            "max_temp": "mean",
            "min_temp": "mean"
        })
        
        # Flatten multi-index columns
        monthly_summary.columns = [
            "region", "year", "month", 
            "monthly_rainfall_sum", "monthly_rainfall_avg", "monthly_rainfall_max",
            "monthly_max_temp_avg", "monthly_min_temp_avg"
        ]
        
        logger.info(f"Generated monthly summary shape: {monthly_summary.shape}")
        return monthly_summary
