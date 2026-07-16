import os
import json
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

# Ingestion loader import
from data_pipeline.ingestion.loader import DataLoaderFactory

# Setup logger
import logging
logger = logging.getLogger("climate_data_pipeline")


class ClimateValidationEngine:
    """
    Validation engine that executes physical boundary verification,
    structural audits, outlier detection, and scores data health.
    """

    def __init__(self, rain_bounds: Tuple[float, float] = (0.0, 2000.0), temp_bounds: Tuple[float, float] = (-10.0, 60.0)):
        self.rain_min, self.rain_max = rain_bounds
        self.temp_min, self.temp_max = temp_bounds

    def validate(self, file_path: str, value_col: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Runs the full validation check on the specified dataset.
        Returns:
            Tuple[pd.DataFrame, Dict[str, Any]]: (validated_clean_df, validation_report)
        """
        logger.info(f"Executing validation engine for: {file_path} (Column: {value_col})")
        
        loader = DataLoaderFactory.get_loader(file_path)
        df = loader.load(file_path)
        total_records = len(df)
        
        if total_records == 0:
            return df, {"error": "Empty dataset"}

        # Track rows with validation errors using a boolean mask
        # True means the row is INVALID (failed at least one check)
        failed_mask = pd.Series(False, index=df.index)

        # 1. Structure Verification
        required_cols = {"date", "region", value_col}
        missing_cols = required_cols - set(df.columns)
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")

        # 2. Check for Missing (Null) Values
        null_indices = df[df[value_col].isnull()].index
        failed_mask.loc[null_indices] = True
        null_count = len(null_indices)

        # 3. Check for Duplicate Records on (region, date)
        dup_mask = df.duplicated(subset=["region", "date"], keep="first")
        dup_indices = df[dup_mask].index
        failed_mask.loc[dup_indices] = True
        dup_count = len(dup_indices)

        # 4. Check for Invalid Dates
        converted_dates = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
        invalid_date_indices = df[converted_dates.isna()].index
        failed_mask.loc[invalid_date_indices] = True
        invalid_dates_count = len(invalid_date_indices)

        # 5. Check for Out-of-bounds Value Violations
        if value_col == "rainfall":
            oob_mask = (df[value_col] < self.rain_min) | (df[value_col] > self.rain_max)
        else:
            oob_mask = (df[value_col] < self.temp_min) | (df[value_col] > self.temp_max)
            
        oob_indices = df[oob_mask].index
        failed_mask.loc[oob_indices] = True
        oob_count = len(oob_indices)

        # 6. Check for Outliers (Z-score > 3.0 on numerical values)
        outlier_count = 0
        outlier_indices = []
        non_null_values = df[value_col].dropna()
        
        if len(non_null_values) > 2:
            std_dev = non_null_values.std()
            if std_dev > 0:
                mean_val = non_null_values.mean()
                z_scores = (non_null_values - mean_val) / std_dev
                outliers = df.loc[z_scores[z_scores.abs() > 3.0].index]
                outlier_indices = outliers.index.tolist()
                failed_mask.loc[outlier_indices] = True
                outlier_count = len(outliers)

        # 7. Calculate Health Score
        # Score = 100 * (1 - (num_failed_rows / total_rows))
        failed_rows_count = failed_mask.sum()
        health_score = round(100.0 * (1.0 - (failed_rows_count / total_records)), 2)
        
        # 8. Separate Clean (Validated) and Invalid rows
        validated_clean_df = df[~failed_mask].copy().reset_index(drop=True)
        
        # 9. Build Telemetry Report
        report = {
            "dataset_file": os.path.basename(file_path),
            "value_column": value_col,
            "metrics": {
                "total_records": total_records,
                "validated_clean_records": len(validated_clean_df),
                "failed_records": int(failed_rows_count),
                "health_score": health_score
            },
            "anomalies": {
                "missing_values": null_count,
                "duplicate_rows": dup_count,
                "invalid_dates": invalid_dates_count,
                "out_of_bounds": oob_count,
                "zscore_outliers": outlier_count
            },
            "flagged_indices": {
                "missing": null_indices.tolist(),
                "duplicates": dup_indices.tolist(),
                "invalid_dates": invalid_date_indices.tolist(),
                "out_of_bounds": oob_indices.tolist(),
                "outliers": outlier_indices
            }
        }
        
        logger.info(f"Validation summary for {value_col}: Score {health_score}/100, Clean records: {len(validated_clean_df)}")
        return validated_clean_df, report
