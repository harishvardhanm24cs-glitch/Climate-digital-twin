import os
import logging
from typing import Dict, Any, Tuple
import pandas as pd
import numpy as np

logger = logging.getLogger("climate_data_pipeline")

class ClimateTransformationEngine:
    """
    Transforms and merges separate gridded climate datasets (Rainfall, Max Temp, Min Temp)
    into a unified spatial-temporal master climate dataset.
    """

    def standardize_column_names(self, df: pd.DataFrame, value_col: str) -> pd.DataFrame:
        """
        Ensures column name of interest aligns to standard names:
        - rainfall
        - max_temperature
        - min_temperature
        """
        df_copy = df.copy()
        
        # Ensure coordinates are lowercase
        rename_map = {}
        for col in df_copy.columns:
            if col.lower() in ["latitude", "lat"]:
                rename_map[col] = "latitude"
            elif col.lower() in ["longitude", "lon", "lng"]:
                rename_map[col] = "longitude"
            elif col.lower() in ["date", "time"]:
                rename_map[col] = "date"
                
        df_copy = df_copy.rename(columns=rename_map)
        
        # Rename target parameter column
        if value_col in df_copy.columns:
            if "rain" in value_col.lower():
                df_copy = df_copy.rename(columns={value_col: "rainfall"})
            elif "max" in value_col.lower() and "temp" in value_col.lower():
                df_copy = df_copy.rename(columns={value_col: "max_temperature"})
            elif "min" in value_col.lower() and "temp" in value_col.lower():
                df_copy = df_copy.rename(columns={value_col: "min_temperature"})
                
        return df_copy

    def merge(
        self, 
        rain_df: pd.DataFrame, 
        max_temp_df: pd.DataFrame, 
        min_temp_df: pd.DataFrame
    ) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Executes a spatial-temporal outer join on ['date', 'latitude', 'longitude'].
        Computes merge audits, duplicates checks, and variable distributions.
        Returns:
            Tuple[pd.DataFrame, Dict[str, Any]]: (merged_df, merge_report)
        """
        logger.info("ClimateTransformationEngine: Executing spatial-temporal outer join")
        
        # 1. Standardize column configurations
        rain_std = self.standardize_column_names(rain_df, "rainfall")
        max_t_std = self.standardize_column_names(max_temp_df, "max_temperature")
        min_t_std = self.standardize_column_names(min_temp_df, "min_temperature")
        
        merge_keys = ["date", "latitude", "longitude"]
        
        # Filter inputs to only required fields
        rain_std = rain_std[merge_keys + ["rainfall"]]
        max_t_std = max_t_std[merge_keys + ["max_temperature"]]
        min_t_std = min_t_std[merge_keys + ["min_temperature"]]
        
        # 2. Perform Outer Joins sequentially
        logger.info("Merging rainfall and max temperature datasets...")
        merged = pd.merge(rain_std, max_t_std, on=merge_keys, how="outer")
        
        logger.info("Merging with min temperature dataset...")
        master_df = pd.merge(merged, min_t_std, on=merge_keys, how="outer")
        
        # 3. Sort values chronologically and spatially
        master_df = master_df.sort_values(by=["date", "latitude", "longitude"]).reset_index(drop=True)
        
        # 4. Validate Merged Records & Quality Checks
        total_records = len(master_df)
        
        # Coordinate boundary validations (India geographic bounds)
        lat_violations = int(np.sum((master_df["latitude"] < 6.0) | (master_df["latitude"] > 38.5)))
        lon_violations = int(np.sum((master_df["longitude"] < 66.5) | (master_df["longitude"] > 100.0)))
        
        # Duplicate record check
        duplicate_count = int(master_df.duplicated(subset=merge_keys).sum())
        
        # Compute null records mapping distributions
        null_rain = int(master_df["rainfall"].isnull().sum())
        null_max_temp = int(master_df["max_temperature"].isnull().sum())
        null_min_temp = int(master_df["min_temperature"].isnull().sum())
        
        # Co-occurrence intersection stats
        rain_present = master_df["rainfall"].notnull()
        max_temp_present = master_df["max_temperature"].notnull()
        min_temp_present = master_df["min_temperature"].notnull()
        
        all_three = int(np.sum(rain_present & max_temp_present & min_temp_present))
        rain_only = int(np.sum(rain_present & ~max_temp_present & ~min_temp_present))
        temp_only = int(np.sum(~rain_present & max_temp_present & min_temp_present))
        
        # Compute Value Stats (ignoring NaNs)
        value_stats = {}
        for col in ["rainfall", "max_temperature", "min_temperature"]:
            val_series = master_df[col].dropna()
            if len(val_series) > 0:
                value_stats[col] = {
                    "min": float(np.min(val_series)),
                    "max": float(np.max(val_series)),
                    "mean": float(np.mean(val_series))
                }
            else:
                value_stats[col] = {"min": None, "max": None, "mean": None}
                
        # 5. Compile Merge Audit Report
        report = {
            "timestamp": pd.Timestamp.now().isoformat() + "Z",
            "total_records": total_records,
            "columns": list(master_df.columns),
            "co_occurrence": {
                "all_three_present": all_three,
                "only_rainfall_present": rain_only,
                "only_temperatures_present": temp_only
            },
            "missingness": {
                "rainfall_missing_count": null_rain,
                "rainfall_missing_percentage": round((null_rain / total_records) * 100, 2) if total_records > 0 else 0.0,
                "max_temperature_missing_count": null_max_temp,
                "max_temperature_missing_percentage": round((null_max_temp / total_records) * 100, 2) if total_records > 0 else 0.0,
                "min_temperature_missing_count": null_min_temp,
                "min_temperature_missing_percentage": round((null_min_temp / total_records) * 100, 2) if total_records > 0 else 0.0,
            },
            "validation": {
                "duplicate_records_on_keys": duplicate_count,
                "latitude_violations_count": lat_violations,
                "longitude_violations_count": lon_violations,
                "status": "PASS" if (duplicate_count == 0 and lat_violations == 0 and lon_violations == 0) else "WARNING"
            },
            "value_statistics": value_stats
        }
        
        logger.info(f"Spatial-temporal merge complete. Master records: {total_records}. Status: {report['validation']['status']}")
        return master_df, report
