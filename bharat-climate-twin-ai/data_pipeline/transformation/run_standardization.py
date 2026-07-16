import os
import sys
import time
import glob
import logging
import pandas as pd
import numpy as np
import yaml

# Add root folder to sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from data_pipeline.monitoring.logger import setup_logger
from data_pipeline.ingestion.rainfall_loader import RainfallLoader
from data_pipeline.ingestion.temperature_loader import TemperatureLoader
from data_pipeline.transformation.standardizer import ClimateDatasetStandardizer

logger = logging.getLogger("climate_data_pipeline")

class ClimateStandardizationEngine:
    """
    Ingests raw NetCDF and GRD datasets, maps them to tabular representation,
    standardizes columns, format, precision, and saves them to the intermediate store.
    """
    
    def __init__(self, config_path: str = "data_pipeline/config.yaml"):
        self.config_path = config_path
        self.config = self.load_config()
        # setup logger (will retrieve already configured logger or initialize rotating handler)
        setup_logger(log_file=self.config["logging"]["pipeline_log"])
        
    def load_config(self) -> dict:
        if not os.path.isabs(self.config_path):
            abs_path = os.path.join(PROJECT_ROOT, self.config_path)
        else:
            abs_path = self.config_path
            
        with open(abs_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def run(self):
        logger.info("=========================================")
        logger.info("Starting Phase 2A - Step 4.1 Standardization Ingestion")
        logger.info("=========================================")
        print("Starting Dataset Standardization...")
        
        paths = self.config["paths"]
        rainfall_dir = os.path.join(PROJECT_ROOT, paths["rainfall_dir"])
        max_temp_dir = os.path.join(PROJECT_ROOT, paths["max_temp_dir"])
        min_temp_dir = os.path.join(PROJECT_ROOT, paths["min_temp_dir"])
        
        intermediate_dir = os.path.join(PROJECT_ROOT, paths["processed_dir"], "intermediate")
        os.makedirs(intermediate_dir, exist_ok=True)
        logger.info(f"Target intermediate directory verified: {intermediate_dir}")
        
        # 1. Standardize Rainfall Datasets (.nc)
        rf_output_path = os.path.join(intermediate_dir, "rainfall_standardized.csv")
        rf_files = sorted(glob.glob(os.path.join(rainfall_dir, "*.nc")))
        logger.info(f"Found {len(rf_files)} rainfall NetCDF files to process.")
        
        if rf_files:
            print("Processing Rainfall NetCDF datasets...")
            # Remove previous file if exists to prevent appending on rerun
            if os.path.exists(rf_output_path):
                os.remove(rf_output_path)
                logger.info(f"Removed pre-existing standardized rainfall file at: {rf_output_path}")
                
            write_header = True
            for f in rf_files:
                start_time = time.perf_counter()
                logger.info(f"Ingesting & standardizing rainfall: {os.path.basename(f)}")
                
                # Load via RainfallLoader
                loader = RainfallLoader(self.config)
                ds = loader.load(f)
                
                # Convert to tabular DataFrame
                df = ds.to_dataframe().reset_index()
                ds.close()
                
                # Rename columns
                column_mapping = {
                    "TIME": "date",
                    "time": "date",
                    "LATITUDE": "latitude",
                    "latitude": "latitude",
                    "LONGITUDE": "longitude",
                    "longitude": "longitude",
                    "RAINFALL": "rainfall",
                    "rainfall": "rainfall"
                }
                # Rename matching keys
                df = df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns})
                
                # Verify columns
                required_cols = ["date", "latitude", "longitude", "rainfall"]
                df = df[required_cols]
                
                # Apply standardizer transformations
                df["date"] = ClimateDatasetStandardizer.standardize_dates(df["date"])
                df["latitude"] = ClimateDatasetStandardizer.standardize_coordinate_precision(df["latitude"], 4)
                df["longitude"] = ClimateDatasetStandardizer.standardize_coordinate_precision(df["longitude"], 4)
                df["rainfall"] = ClimateDatasetStandardizer.standardize_numeric_precision(df["rainfall"], 2)
                
                # Write/Append incrementally to CSV
                # Note: In pandas, float NaN values are written as empty strings in CSVs by default (na_rep="")
                df.to_csv(rf_output_path, mode="a", index=False, header=write_header, na_rep="")
                write_header = False
                
                elapsed = time.perf_counter() - start_time
                logger.info(f"Completed rainfall file: {os.path.basename(f)} (Rows: {len(df)}) in {elapsed:.4f}s")
            print(f"Rainfall standardized dataset saved to: {os.path.relpath(rf_output_path, PROJECT_ROOT)}")

        # 2. Standardize Max Temperature Datasets (.grd)
        max_output_path = os.path.join(intermediate_dir, "max_temperature_standardized.csv")
        max_files = sorted(glob.glob(os.path.join(max_temp_dir, "*.GRD")))
        logger.info(f"Found {len(max_files)} max temperature binary files to process.")
        
        if max_files:
            print("Processing Max Temperature GRD datasets...")
            if os.path.exists(max_output_path):
                os.remove(max_output_path)
                logger.info(f"Removed pre-existing standardized max temperature file at: {max_output_path}")
                
            write_header = True
            for f in max_files:
                start_time = time.perf_counter()
                logger.info(f"Ingesting & standardizing max temperature: {os.path.basename(f)}")
                
                # Load via TemperatureLoader
                loader = TemperatureLoader(self.config)
                ds = loader.load(f)
                
                # Vectorized flattening
                dates = pd.date_range(start=f"{ds.year}-01-01", periods=ds.days, freq="D")
                lats = np.arange(7.5, 38.5, 1.0)
                lons = np.arange(67.5, 98.5, 1.0)
                
                num_days, num_lats, num_lons = ds.data.shape
                lon_grid, lat_grid = np.meshgrid(lons, lats)
                
                flat_lons = np.tile(lon_grid.ravel(), num_days)
                flat_lats = np.tile(lat_grid.ravel(), num_days)
                flat_dates = np.repeat([d.strftime('%Y-%m-%d') for d in dates], num_lats * num_lons)
                flat_vals = ds.data.ravel()
                
                df = pd.DataFrame({
                    "date": flat_dates,
                    "latitude": flat_lats,
                    "longitude": flat_lons,
                    "max_temperature": flat_vals
                })
                
                # Apply standardizer transformations
                df["date"] = ClimateDatasetStandardizer.standardize_dates(df["date"])
                df["latitude"] = ClimateDatasetStandardizer.standardize_coordinate_precision(df["latitude"], 4)
                df["longitude"] = ClimateDatasetStandardizer.standardize_coordinate_precision(df["longitude"], 4)
                
                # Sanitize sentinels (replace 99.9 with NaN)
                df["max_temperature"] = ClimateDatasetStandardizer.sanitize_temperature_sentinels(df["max_temperature"], 99.0)
                df["max_temperature"] = ClimateDatasetStandardizer.standardize_numeric_precision(df["max_temperature"], 2)
                
                # Write/Append
                df.to_csv(max_output_path, mode="a", index=False, header=write_header, na_rep="")
                write_header = False
                
                elapsed = time.perf_counter() - start_time
                logger.info(f"Completed max temperature file: {os.path.basename(f)} (Rows: {len(df)}) in {elapsed:.4f}s")
            print(f"Max Temperature standardized saved to: {os.path.relpath(max_output_path, PROJECT_ROOT)}")

        # 3. Standardize Min Temperature Datasets (.grd)
        min_output_path = os.path.join(intermediate_dir, "min_temperature_standardized.csv")
        min_files = sorted(glob.glob(os.path.join(min_temp_dir, "*.GRD")))
        logger.info(f"Found {len(min_files)} min temperature binary files to process.")
        
        if min_files:
            print("Processing Min Temperature GRD datasets...")
            if os.path.exists(min_output_path):
                os.remove(min_output_path)
                logger.info(f"Removed pre-existing standardized min temperature file at: {min_output_path}")
                
            write_header = True
            for f in min_files:
                start_time = time.perf_counter()
                logger.info(f"Ingesting & standardizing min temperature: {os.path.basename(f)}")
                
                # Load via TemperatureLoader
                loader = TemperatureLoader(self.config)
                ds = loader.load(f)
                
                # Vectorized flattening
                dates = pd.date_range(start=f"{ds.year}-01-01", periods=ds.days, freq="D")
                lats = np.arange(7.5, 38.5, 1.0)
                lons = np.arange(67.5, 98.5, 1.0)
                
                num_days, num_lats, num_lons = ds.data.shape
                lon_grid, lat_grid = np.meshgrid(lons, lats)
                
                flat_lons = np.tile(lon_grid.ravel(), num_days)
                flat_lats = np.tile(lat_grid.ravel(), num_days)
                flat_dates = np.repeat([d.strftime('%Y-%m-%d') for d in dates], num_lats * num_lons)
                flat_vals = ds.data.ravel()
                
                df = pd.DataFrame({
                    "date": flat_dates,
                    "latitude": flat_lats,
                    "longitude": flat_lons,
                    "min_temperature": flat_vals
                })
                
                # Apply standardizer transformations
                df["date"] = ClimateDatasetStandardizer.standardize_dates(df["date"])
                df["latitude"] = ClimateDatasetStandardizer.standardize_coordinate_precision(df["latitude"], 4)
                df["longitude"] = ClimateDatasetStandardizer.standardize_coordinate_precision(df["longitude"], 4)
                
                # Sanitize sentinels (replace 99.9 with NaN)
                df["min_temperature"] = ClimateDatasetStandardizer.sanitize_temperature_sentinels(df["min_temperature"], 99.0)
                df["min_temperature"] = ClimateDatasetStandardizer.standardize_numeric_precision(df["min_temperature"], 2)
                
                # Write/Append
                df.to_csv(min_output_path, mode="a", index=False, header=write_header, na_rep="")
                write_header = False
                
                elapsed = time.perf_counter() - start_time
                logger.info(f"Completed min temperature file: {os.path.basename(f)} (Rows: {len(df)}) in {elapsed:.4f}s")
            print(f"Min Temperature standardized saved to: {os.path.relpath(min_output_path, PROJECT_ROOT)}")

        print("Standardization execution completed successfully.")
        logger.info("=========================================")
        logger.info("Phase 2A - Step 4.1 Standardization Ingestion Completed Successfully")
        logger.info("=========================================")

if __name__ == "__main__":
    config_path = sys.argv[1] if len(sys.argv) > 1 else "data_pipeline/config.yaml"
    engine = ClimateStandardizationEngine(config_path=config_path)
    engine.run()
