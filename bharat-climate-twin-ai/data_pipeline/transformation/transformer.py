import pandas as pd
from typing import Dict, List

# Logger setup
import logging
logger = logging.getLogger("climate_data_pipeline")


class DataTransformer:
    """
    Combines independent parameters (Rainfall, Max/Min Temp) into a unified dataset
    and handles regional partitioning.
    """

    @staticmethod
    def merge_datasets(
        rainfall_df: pd.DataFrame, 
        max_temp_df: pd.DataFrame, 
        min_temp_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Performs an outer merge on (region, date) of all three datasets.
        """
        logger.info("Merging individual parameter dataframes on (region, date)")
        
        # Outer merge first two
        merged = pd.merge(
            rainfall_df, max_temp_df, 
            on=["region", "date"], 
            how="outer"
        )
        
        # Outer merge third
        merged = pd.merge(
            merged, min_temp_df, 
            on=["region", "date"], 
            how="outer"
        )
        
        # Sort chronologically by region and date
        merged = merged.sort_values(by=["region", "date"]).reset_index(drop=True)
        logger.info(f"Merged master dataframe shape: {merged.shape}")
        
        return merged

    @staticmethod
    def generate_regional_subsets(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """
        Splits the unified dataframe into region-specific datasets.
        """
        logger.info("Splitting master dataset into regional subsets")
        regions = df["region"].unique()
        subsets = {}
        
        for region in regions:
            region_df = df[df["region"] == region].copy().reset_index(drop=True)
            subsets[region] = region_df
            logger.info(f"Regional subset created: {region} ({len(region_df)} records)")
            
        return subsets
