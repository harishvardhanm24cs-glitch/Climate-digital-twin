import os
import sys
import json

# Setup root path imports
project_root = "d:/Climate digital twin/bharat-climate-twin-ai"
sys.path.append(project_root)

from data_pipeline.cleaning.engine import ClimateCleaningEngine
from data_pipeline.monitoring.logger import setup_logger

def run_dataset_cleaning():
    # Setup log system
    logger = setup_logger("logs/pipeline.log")
    logger.info("Initializing Climate Cleaning Runner Engine")

    # Define paths
    raw_dir = os.path.join(project_root, "data/raw")
    processed_dir = os.path.join(project_root, "data/processed")
    reports_dir = os.path.join(project_root, "logs/cleaning_reports")
    
    os.makedirs(processed_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)

    # Initialize Cleaning Engine
    engine = ClimateCleaningEngine()

    targets = [
        {"file": "imd_rainfall.csv", "col": "rainfall", "output": "cleaned_rainfall.csv"},
        {"file": "imd_max_temp.csv", "col": "max_temp", "output": "cleaned_max_temp.csv"},
        {"file": "imd_min_temp.csv", "col": "min_temp", "output": "cleaned_min_temp.csv"}
    ]

    for target in targets:
        input_path = os.path.join(raw_dir, target["file"])
        output_path = os.path.join(processed_dir, target["output"])
        report_path = os.path.join(reports_dir, f"cleaning_report_{target['col']}.json")

        if not os.path.exists(input_path):
            logger.error(f"Input file not found for cleaning: {input_path}")
            continue

        # Execute cleaning pipeline
        clean_df, report = engine.clean(input_path, target["col"])

        # Save clean CSV
        clean_df.to_csv(output_path, index=False)
        logger.info(f"Saved cleaned records to: {output_path}")

        # Save JSON diagnostics report
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4)
        logger.info(f"Cleaning report saved: {report_path}")
        
        metrics = report["metrics"]
        print(f"Dataset: {target['file']} | Raw Count: {metrics['raw_records_count']} | Cleaned Count: {metrics['cleaned_records_count']} | Duplicates Dropped: {metrics['duplicates_removed']} | Nulls Imputed: {metrics['null_values_imputed']}")


if __name__ == "__main__":
    run_dataset_cleaning()
