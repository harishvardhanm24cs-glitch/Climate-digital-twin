import os
import sys
import json
import pandas as pd
import numpy as np
import time
from typing import Dict, Any

# Setup project path imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from data_pipeline.geospatial.grid_engine import GeospatialGridEngine
from data_pipeline.monitoring.logger import setup_logger

def run_geospatial_pipeline():
    # Setup logger
    logger = setup_logger("logs/pipeline.log")
    logger.info("Initializing Geospatial Climate Grid Engine Runner")

    # Define paths
    processed_dir = os.path.join(PROJECT_ROOT, "data/processed")
    reports_dir = os.path.join(PROJECT_ROOT, "logs/geospatial_reports")
    
    os.makedirs(processed_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)

    master_csv_path = os.path.join(processed_dir, "climate_master.csv")
    if not os.path.exists(master_csv_path):
        error_msg = f"Master climate dataset not found: {master_csv_path}. Run merging runner first."
        logger.error(error_msg)
        print(error_msg)
        sys.exit(1)

    # 1. Load actual unified master climate dataset
    start_time = time.perf_counter()
    logger.info(f"Loading master climate dataset: {master_csv_path}")
    print("Reading unified master climate dataset...")
    
    # Process in chunks or load since it's only 25 million rows (about 700MB, easily fits in pandas)
    master_df = pd.read_csv(master_csv_path)
    logger.info(f"Loaded master climate dataset shape: {master_df.shape}")
    print(f"Dataset loaded. Total rows: {len(master_df)}")

    # 2. Instantiate Grid Engine (0.25° resolution)
    engine = GeospatialGridEngine(resolution=0.25)

    # 3. Filter and assign sequential Grid IDs
    print("Filtering coordinates and generating Digital Twin spatial grid cells...")
    try:
        gridded_df = engine.discretize_records(master_df)
    except Exception as e:
        logger.error(f"Geospatial grid discretization process failed: {str(e)}", exc_info=True)
        print(f"Error during gridding: {str(e)}")
        sys.exit(1)

    # 4. Save CSV output
    output_path = os.path.join(processed_dir, "tamil_nadu_climate_grid.csv")
    print("Saving Tamil Nadu climate grid dataset...")
    gridded_df.to_csv(output_path, index=False, na_rep="")
    logger.info(f"Exported discretized Tamil Nadu climate grid to: {output_path} (Shape: {gridded_df.shape})")

    # 5. Compile and export geospatial metadata
    logger.info("Compiling geospatial metadata details")
    
    # Calculate geographical bounding box of output grids
    if len(gridded_df) > 0:
        min_lat = float(gridded_df["latitude"].min())
        max_lat = float(gridded_df["latitude"].max())
        min_lon = float(gridded_df["longitude"].min())
        max_lon = float(gridded_df["longitude"].max())
        unique_cells = sorted(gridded_df["grid_id"].unique().tolist())
        total_cells = len(unique_cells)
        start_date = gridded_df["date"].min()
        end_date = gridded_df["date"].max()
        
        # Calculate statistics
        avg_rain = float(gridded_df["rainfall"].dropna().mean()) if len(gridded_df["rainfall"].dropna()) > 0 else 0.0
        max_temp = float(gridded_df["max_temperature"].dropna().max()) if len(gridded_df["max_temperature"].dropna()) > 0 else 0.0
        min_temp = float(gridded_df["min_temperature"].dropna().min()) if len(gridded_df["min_temperature"].dropna()) > 0 else 0.0
    else:
        min_lat = max_lat = min_lon = max_lon = 0.0
        unique_cells = []
        total_cells = 0
        start_date = end_date = None
        avg_rain = max_temp = min_temp = 0.0
        
    metadata = {
        "dataset_name": "Tamil Nadu Climatological Spatial Grid Cells",
        "coordinate_reference_system": "EPSG:4326 (WGS 84 - 2D Geographic)",
        "grid_resolution_degrees": engine.resolution,
        "grid_resolution_approx_km": float(engine.resolution * 110.0), # 1 deg ~ 110 km
        "temporal_range": {
            "start_date": start_date,
            "end_date": end_date
        },
        "bounding_box": {
            "south_latitude": min_lat,
            "north_latitude": max_lat,
            "west_longitude": min_lon,
            "east_longitude": max_lon
        },
        "total_records_processed": len(master_df),
        "total_grid_cells_mapped": total_cells,
        "mapped_grid_ids": unique_cells,
        "climate_statistics": {
            "average_rainfall_mm": avg_rain,
            "max_recorded_temp_c": max_temp,
            "min_recorded_temp_c": min_temp
        }
    }

    # Save JSON metadata
    metadata_path = os.path.join(reports_dir, "tamil_nadu_metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4)
    logger.info(f"Geospatial metadata report written to: {metadata_path}")

    elapsed = time.perf_counter() - start_time
    print("=================================================================")
    print("Geospatial Climate Grid Engine Completed Successfully!")
    print(f"Output File: {os.path.relpath(output_path, PROJECT_ROOT)}")
    print(f"Spatial Metadata: {os.path.relpath(metadata_path, PROJECT_ROOT)}")
    print(f"Total Gridded Rows: {len(gridded_df)}")
    print(f"Unique Grid Cells Mapped: {total_cells}")
    print(f"CRS Standard: {metadata['coordinate_reference_system']}")
    print(f"Execution Time: {elapsed:.2f}s")
    print("=================================================================")

if __name__ == "__main__":
    run_geospatial_pipeline()
