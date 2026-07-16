import os
import sys
import json
import time
import logging
import pandas as pd
import yaml

# Add root folder to sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from data_pipeline.monitoring.logger import setup_logger
from data_pipeline.transformation.engine import ClimateTransformationEngine

logger = logging.getLogger("climate_data_pipeline")

class ClimateMergingRunner:
    """
    Runner class to load intermediate standardized CSVs, perform the spatial-temporal outer join,
    compute statistics, and write files to the processed master location.
    """
    
    def __init__(self, config_path: str = "data_pipeline/config.yaml"):
        self.config_path = config_path
        self.config = self.load_config()
        # Initialize logs
        setup_logger(log_file=self.config["logging"]["pipeline_log"])
        self.engine = ClimateTransformationEngine()
        
    def load_config(self) -> dict:
        if not os.path.isabs(self.config_path):
            abs_path = os.path.join(PROJECT_ROOT, self.config_path)
        else:
            abs_path = self.config_path
            
        with open(abs_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def run(self):
        logger.info("=========================================")
        logger.info("Starting Phase 2A - Step 4.2 Climate Master Dataset Merging")
        logger.info("=========================================")
        print("Starting Dataset Merging...")
        
        paths = self.config["paths"]
        intermediate_dir = os.path.join(PROJECT_ROOT, paths["processed_dir"], "intermediate")
        processed_dir = os.path.join(PROJECT_ROOT, paths["processed_dir"])
        
        rain_path = os.path.join(intermediate_dir, "rainfall_standardized.csv")
        max_t_path = os.path.join(intermediate_dir, "max_temperature_standardized.csv")
        min_t_path = os.path.join(intermediate_dir, "min_temperature_standardized.csv")
        
        # Verify inputs exist
        for p in [rain_path, max_t_path, min_t_path]:
            if not os.path.exists(p):
                error_msg = f"Intermediate file not found: {p}. Run Step 4.1 first."
                logger.error(error_msg)
                print(error_msg)
                sys.exit(1)
                
        # 1. Load intermediate CSVs
        start_time = time.perf_counter()
        print("Reading intermediate standardized datasets...")
        logger.info("Loading intermediate standardized files...")
        
        rain_df = pd.read_csv(rain_path)
        max_t_df = pd.read_csv(max_t_path)
        min_t_df = pd.read_csv(min_t_path)
        
        logger.info(f"Loaded rainfall shape: {rain_df.shape}, max_temp shape: {max_t_df.shape}, min_temp shape: {min_t_df.shape}")
        
        # 2. Merge Datasets
        print("Merging datasets on date, latitude, and longitude...")
        master_df, report = self.engine.merge(rain_df, max_t_df, min_t_df)
        
        # 3. Save outputs
        print("Saving climate master dataset...")
        master_output_path = os.path.join(PROJECT_ROOT, paths["master_output"])
        
        # Ensure output processed directory exists
        os.makedirs(os.path.dirname(master_output_path), exist_ok=True)
        
        # Write to CSV
        master_df.to_csv(master_output_path, index=False, na_rep="")
        logger.info(f"Master climate dataset written to: {master_output_path} (Shape: {master_df.shape})")
        print(f"Master climate dataset saved to: {os.path.relpath(master_output_path, PROJECT_ROOT)}")
        
        # Save Merge Report
        merge_report_path = os.path.join(PROJECT_ROOT, "data_pipeline/merge_report.json")
        with open(merge_report_path, "w", encoding="utf-8") as rf:
            json.dump(report, rf, indent=2)
        logger.info(f"Merge audit report written to: {merge_report_path}")
        print(f"Merge report saved to: data_pipeline/merge_report.json")
        
        elapsed = time.perf_counter() - start_time
        print(f"Dataset merging completed successfully in {elapsed:.2f}s.")
        logger.info(f"Dataset merging runner complete in {elapsed:.4f}s.")

if __name__ == "__main__":
    config_path = sys.argv[1] if len(sys.argv) > 1 else "data_pipeline/config.yaml"
    runner = ClimateMergingRunner(config_path=config_path)
    runner.run()
