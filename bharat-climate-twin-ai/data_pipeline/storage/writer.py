import os
import pandas as pd
from typing import Dict

# Logger setup
import logging
logger = logging.getLogger("climate_data_pipeline")


class DataWriter:
    """
    Saves clean master files, monthly summaries, and regional partitions
    to the designated processed directories.
    """

    def __init__(self, processed_dir: str):
        self.processed_dir = processed_dir
        os.makedirs(processed_dir, exist_ok=True)
        logger.info(f"Storage directory prepared: {self.processed_dir}")

    def save_master_dataset(self, df: pd.DataFrame, file_name: str = "climate_master.csv") -> str:
        """
        Saves the complete integrated dataset to CSV.
        """
        target_path = os.path.join(self.processed_dir, file_name)
        logger.info(f"Saving master climate dataset to: {target_path}")
        
        try:
            df.to_csv(target_path, index=False)
            logger.info(f"Master file saved successfully. Records count: {len(df)}")
            return target_path
        except Exception as e:
            logger.error(f"Failed to write master dataset: {str(e)}")
            raise e

    def save_monthly_summary(self, df: pd.DataFrame, file_name: str = "climate_monthly_summary.csv") -> str:
        """
        Saves the aggregated monthly summary dataset.
        """
        target_path = os.path.join(self.processed_dir, file_name)
        logger.info(f"Saving monthly summary dataset to: {target_path}")
        
        try:
            df.to_csv(target_path, index=False)
            logger.info(f"Monthly summary saved successfully. Records count: {len(df)}")
            return target_path
        except Exception as e:
            logger.error(f"Failed to write monthly summary: {str(e)}")
            raise e

    def save_regional_subsets(self, subsets: Dict[str, pd.DataFrame]) -> None:
        """
        Saves each regional dataframe to a separate file (e.g. climate_region_West.csv).
        """
        logger.info(f"Writing {len(subsets)} regional subsets to disk")
        
        for region, df in subsets.items():
            # Clean region name for safe file writing
            clean_name = "".join([c if c.isalnum() else "_" for c in region.lower()])
            file_name = f"climate_region_{clean_name}.csv"
            target_path = os.path.join(self.processed_dir, file_name)
            
            try:
                df.to_csv(target_path, index=False)
                logger.info(f"Saved regional subset: {file_name} ({len(df)} rows)")
            except Exception as e:
                logger.error(f"Failed to write regional file for {region}: {str(e)}")
                raise e
