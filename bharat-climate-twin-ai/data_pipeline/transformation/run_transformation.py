import os
import sys
import json
import pandas as pd

# Setup root path imports
project_root = "d:/Climate digital twin/bharat-climate-twin-ai"
sys.path.append(project_root)

from data_pipeline.transformation.engine import ClimateTransformationEngine
from data_pipeline.monitoring.logger import setup_logger

def run_dataset_transformation():
    # Setup log system
    logger = setup_logger("logs/pipeline.log")
    logger.info("Initializing Climate Transformation Runner Engine")

    # Define paths
    processed_dir = os.path.join(project_root, "data/processed")
    reports_dir = os.path.join(project_root, "logs/transformation_reports")
    
    os.makedirs(reports_dir, exist_ok=True)

    # Initialize Engine
    engine = ClimateTransformationEngine()

    # Load cleaned files
    rain_path = os.path.join(processed_dir, "cleaned_rainfall.csv")
    max_t_path = os.path.join(processed_dir, "cleaned_max_temp.csv")
    min_t_path = os.path.join(processed_dir, "cleaned_min_temp.csv")

    if not (os.path.exists(rain_path) and os.path.exists(max_t_path) and os.path.exists(min_t_path)):
        logger.error("Cleaned input files are missing in processed directory. Run cleaning step first.")
        return

    # Load DataFrames
    rain_df = pd.read_csv(rain_path)
    max_t_df = pd.read_csv(max_t_path)
    min_t_df = pd.read_csv(min_t_path)

    # Run transformation
    master_df, report = engine.merge(rain_df, max_t_df, min_t_df)

    # Export master climate dataset
    output_path = os.path.join(processed_dir, "climate_master.csv")
    master_df.to_csv(output_path, index=False)
    logger.info(f"Saved merged climate master dataset to: {output_path}")

    # Save JSON diagnostics report
    report_path = os.path.join(reports_dir, "transformation_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)
    logger.info(f"Transformation report saved: {report_path}")
    
    print(f"Merge Complete! Total Master Records: {report['total_merged_records']} | Keys: {report['keys_merged_on']}")


if __name__ == "__main__":
    run_dataset_transformation()
