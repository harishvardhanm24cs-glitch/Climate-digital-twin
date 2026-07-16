import pandas as pd
import numpy as np

# Logger setup
import logging
logger = logging.getLogger("climate_data_pipeline")


class DataCleaner:
    """
    Cleans datasets by removing duplicates, normalizing dates, and filling nulls.
    """
    
    @staticmethod
    def clean_dataset(df: pd.DataFrame, value_col: str) -> pd.DataFrame:
        """
        Cleans the DataFrame:
        - Drops duplicates on (region, date).
        - Standardizes date strings to YYYY-MM-DD.
        - Handles null values per region using linear interpolation.
        """
        logger.info(f"Cleaning dataset for: {value_col}")
        cleaned_df = df.copy()
        
        # 1. Standardize date formatting
        try:
            cleaned_df["date"] = pd.to_datetime(cleaned_df["date"]).dt.strftime("%Y-%m-%d")
        except Exception as e:
            logger.error(f"Date formatting normalization failed: {str(e)}")
            raise e

        # 2. Handle duplicates: group by region and date, taking the mean of value
        before_count = len(cleaned_df)
        cleaned_df = cleaned_df.groupby(["region", "date"], as_index=False).agg({value_col: "mean"})
        after_count = len(cleaned_df)
        
        if before_count - after_count > 0:
            logger.info(f"Removed {before_count - after_count} duplicate rows on region-date index.")

        # 3. Handle null values per region using interpolation
        # Sort values first to ensure proper interpolation along timeline
        cleaned_df = cleaned_df.sort_values(by=["region", "date"])
        
        null_count_before = cleaned_df[value_col].isnull().sum()
        if null_count_before > 0:
            # Interpolate per group (region)
            cleaned_df[value_col] = cleaned_df.groupby("region")[value_col].transform(
                lambda x: x.interpolate(method="linear", limit_direction="both")
            )
            # If any remaining (e.g. whole region is null), fill with zero/baseline
            cleaned_df[value_col] = cleaned_df[value_col].fillna(0.0)
            
            null_count_after = cleaned_df[value_col].isnull().sum()
            logger.info(f"Null values resolved. Counts: {null_count_before} before, {null_count_after} remaining.")

        # 4. Range capping to prevent anomalies propagating
        if value_col == "rainfall":
            # Cap negative rain to zero
            neg_mask = cleaned_df[value_col] < 0
            if neg_mask.any():
                logger.info(f"Capped {neg_mask.sum()} negative rainfall values to 0.0 mm.")
                cleaned_df.loc[neg_mask, value_col] = 0.0

        return cleaned_df
