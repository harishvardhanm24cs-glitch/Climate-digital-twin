import os
import re
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

# Ingestion loader import
from data_pipeline.ingestion.loader import DataLoaderFactory

# Setup logger
import logging
logger = logging.getLogger("climate_data_pipeline")


class ClimateCleaningEngine:
    """
    Standardises, cleans, and normalises raw climate datasets.
    Handles duplicate coordinates, missing variables, date mismatches, and unit conversions.
    """

    def standardize_columns(self, df: pd.DataFrame, expected_value_col: str) -> pd.DataFrame:
        """
        Maps dirty column names (e.g. 'DATE', 'Region_Name', 'Rainfall(mm)') to standardized keys:
        - date
        - region
        - expected_value_col
        """
        logger.info(f"Standardising columns. Target value col: {expected_value_col}")
        df_copy = df.copy()
        
        # Regex mappings to standard keys (case insensitive)
        column_map = {}
        for col in df_copy.columns:
            col_lower = col.lower().strip()
            
            # Map Date
            if "date" in col_lower or "time" in col_lower:
                column_map[col] = "date"
            # Map Region
            elif "region" in col_lower or "grid" in col_lower or "station" in col_lower:
                column_map[col] = "region"
            # Map Value Column
            elif expected_value_col == "rainfall" and ("rain" in col_lower or "precip" in col_lower):
                column_map[col] = "rainfall"
            elif expected_value_col == "max_temp" and ("max" in col_lower and "temp" in col_lower):
                column_map[col] = "max_temp"
            elif expected_value_col == "min_temp" and ("min" in col_lower and "temp" in col_lower):
                column_map[col] = "min_temp"

        # Apply mapping
        df_copy = df_copy.rename(columns=column_map)
        
        # Verify renaming was successful
        required = {"date", "region", expected_value_col}
        missing = required - set(df_copy.columns)
        if missing:
            # Fallback direct positioning rename if regex matching failed
            logger.warning(f"Regex mapping failed to find columns: {missing}. Falling back to index-based renaming.")
            if len(df_copy.columns) >= 3:
                df_copy.columns = ["date", "region", expected_value_col] + list(df_copy.columns[3:])
            else:
                raise ValueError(f"Unable to standardise schema. Required columns missing: {missing}")
                
        return df_copy

    def normalize_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Converts dates to ISO format string 'YYYY-MM-DD'.
        """
        df_copy = df.copy()
        try:
            df_copy["date"] = pd.to_datetime(df_copy["date"]).dt.strftime("%Y-%m-%d")
            return df_copy
        except Exception as e:
            logger.error(f"Failed to normalise dates: {str(e)}")
            raise e

    def remove_duplicates(self, df: pd.DataFrame, value_col: str) -> Tuple[pd.DataFrame, int]:
        """
        Groups duplicate coordinates on (region, date) and averages the observations value.
        """
        before_len = len(df)
        df_copy = df.copy()
        
        # Average duplicates
        df_copy = df_copy.groupby(["region", "date"], as_index=False).agg({value_col: "mean"})
        after_len = len(df_copy)
        
        duplicates_removed = before_len - after_len
        logger.info(f"Removed {duplicates_removed} duplicate records.")
        return df_copy, duplicates_removed

    def impute_missing_values(self, df: pd.DataFrame, value_col: str) -> Tuple[pd.DataFrame, int]:
        """
        Sequentially resolves null values per region:
        1. Linear Interpolation along sorted chronological steps.
        2. Forward Fill (ffill) for trailing nulls.
        3. Backward Fill (bfill) for leading nulls.
        """
        df_copy = df.copy()
        df_copy = df_copy.sort_values(by=["region", "date"]).reset_index(drop=True)
        
        null_count_before = df_copy[value_col].isnull().sum()
        if null_count_before == 0:
            return df_copy, 0

        # Run sequential imputation grouped by region
        def impute_group(group: pd.Series) -> pd.Series:
            # 1. Linear interpolation
            interpolated = group.interpolate(method="linear", limit_direction="both")
            # 2. Forward fill
            ffilled = interpolated.ffill()
            # 3. Backward fill
            bfilled = ffilled.bfill()
            # 4. Final safety fill
            default_val = 0.0 if value_col == "rainfall" else 25.0
            return bfilled.fillna(default_val)

        df_copy[value_col] = df_copy.groupby("region")[value_col].transform(impute_group)
        
        null_count_after = df_copy[value_col].isnull().sum()
        imputed_count = int(null_count_before - null_count_after)
        logger.info(f"Imputed {imputed_count} null value slots using linear/ffill/bfill sequence.")
        
        return df_copy, imputed_count

    def normalize_units(self, df: pd.DataFrame, value_col: str) -> Tuple[pd.DataFrame, int]:
        """
        Standardizes physical climate units:
        - Kelvin to Celsius if values average > 100.
        - Fahrenheit to Celsius if values average > 60 and not Kelvin.
        - Rainfall negative values capped at 0.0.
        """
        df_copy = df.copy()
        conversions_count = 0
        
        if value_col in ["max_temp", "min_temp"]:
            mean_val = df_copy[value_col].mean()
            # 1. Kelvin conversion
            if mean_val > 100.0:
                logger.info(f"Kelvin scale detected in {value_col}. Normalising to Celsius.")
                df_copy[value_col] = df_copy[value_col] - 273.15
                conversions_count = len(df_copy)
            # 2. Fahrenheit conversion
            elif mean_val > 55.0:
                logger.info(f"Fahrenheit scale detected in {value_col}. Normalising to Celsius.")
                df_copy[value_col] = (df_copy[value_col] - 32.0) * 5.0 / 9.0
                conversions_count = len(df_copy)
        elif value_col == "rainfall":
            # Cap negative values
            neg_mask = df_copy[value_col] < 0.0
            if neg_mask.any():
                conversions_count = int(neg_mask.sum())
                logger.info(f"Capping {conversions_count} negative rainfall values to 0.0 mm.")
                df_copy.loc[neg_mask, value_col] = 0.0
                
        return df_copy, conversions_count

    def clean(self, file_path: str, expected_value_col: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Runs the full standardized cleaning pipeline on the input dataset.
        Returns:
            Tuple[pd.DataFrame, Dict[str, Any]]: (cleaned_df, cleaning_report)
        """
        loader = DataLoaderFactory.get_loader(file_path)
        raw_df = loader.load(file_path)
        total_raw = len(raw_df)

        # 1. Standardize columns
        df = self.standardize_columns(raw_df, expected_value_col)

        # 2. Normalize dates
        df = self.normalize_dates(df)

        # 3. Standardize units
        df, units_converted = self.normalize_units(df, expected_value_col)

        # 4. Remove duplicates
        df, dups_removed = self.remove_duplicates(df, expected_value_col)

        # 5. Impute missing values
        df, nulls_imputed = self.impute_missing_values(df, expected_value_col)

        report = {
            "dataset_file": os.path.basename(file_path),
            "value_column": expected_value_col,
            "metrics": {
                "raw_records_count": total_raw,
                "cleaned_records_count": len(df),
                "duplicates_removed": dups_removed,
                "null_values_imputed": nulls_imputed,
                "units_converted_count": units_converted
            }
        }

        logger.info(f"Cleaning complete for {expected_value_col}. Final count: {len(df)}")
        return df, report
