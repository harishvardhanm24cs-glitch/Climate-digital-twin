import os
import sys
import json

# Setup root path imports
project_root = "d:/Climate digital twin/bharat-climate-twin-ai"
sys.path.append(project_root)

from data_pipeline.validation.engine import ClimateValidationEngine
from data_pipeline.monitoring.logger import setup_logger

def run_dataset_validation():
    # Setup log system
    logger = setup_logger("logs/pipeline.log")
    logger.info("Initializing Climate Validation Runner Engine")

    # Define paths
    raw_dir = os.path.join(project_root, "data/raw")
    processed_dir = os.path.join(project_root, "data/processed")
    reports_dir = os.path.join(project_root, "logs/validation_reports")
    
    os.makedirs(processed_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)

    # Initialize Engine (Rules: Rainfall [0, 2000] mm, Temp [-10, 60] °C)
    engine = ClimateValidationEngine(
        rain_bounds=(0.0, 2000.0),
        temp_bounds=(-10.0, 60.0)
    )

    targets = [
        {"file": "imd_rainfall.csv", "col": "rainfall", "output": "validated_rainfall.csv"},
        {"file": "imd_max_temp.csv", "col": "max_temp", "output": "validated_max_temp.csv"},
        {"file": "imd_min_temp.csv", "col": "min_temp", "output": "validated_min_temp.csv"}
    ]

    for target in targets:
        input_path = os.path.join(raw_dir, target["file"])
        output_path = os.path.join(processed_dir, target["output"])
        report_path = os.path.join(reports_dir, f"validation_report_{target['col']}.json")

        if not os.path.exists(input_path):
            logger.error(f"Input file not found for validation: {input_path}")
            continue

        # Execute validation
        clean_df, report = engine.validate(input_path, target["col"])

        # Write clean dataset
        clean_df.to_csv(output_path, index=False)
        logger.info(f"Saved validated clean records to: {output_path}")

        # Write JSON diagnostics report
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4)
        logger.info(f"Diagnostics report saved: {report_path}")
        
        print(f"Dataset: {target['file']} | Health Score: {report['metrics']['health_score']}% | Clean Count: {report['metrics']['validated_clean_records']}")


if __name__ == "__main__":
    run_dataset_validation()
