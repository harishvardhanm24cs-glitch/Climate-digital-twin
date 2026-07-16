import os
import sys
import json
import pandas as pd
import numpy as np
from typing import Dict, Any

# Setup project path imports
project_root = "d:/Climate digital twin/bharat-climate-twin-ai"
sys.path.append(project_root)

from data_pipeline.feature_engineering.engine import ClimateFeatureEngine
from data_pipeline.monitoring.logger import setup_logger


def run_feature_generation():
    # Setup logger
    logger = setup_logger("logs/pipeline.log")
    logger.info("Initializing Climate Feature Engineering Runner")

    # Define paths
    processed_dir = os.path.join(project_root, "data/processed")
    reports_dir = os.path.join(project_root, "logs/feature_reports")
    os.makedirs(reports_dir, exist_ok=True)

    # Inputs and Outputs
    input_path = os.path.join(processed_dir, "climate_master.csv")
    output_path = os.path.join(processed_dir, "climate_features.csv")

    if not os.path.exists(input_path):
        logger.error(f"Input master climate dataset not found at: {input_path}. Make sure to run transformation stage first.")
        print(f"Error: {input_path} not found.")
        sys.exit(1)

    # Load dataframe
    logger.info(f"Loading master dataset from: {input_path}")
    df = pd.read_csv(input_path)

    # Initialize Engine and run
    engine = ClimateFeatureEngine()
    try:
        enriched_df = engine.run_pipeline(df)
    except Exception as e:
        logger.error(f"Feature engineering pipeline run failed: {str(e)}", exc_info=True)
        print(f"Error during feature generation: {str(e)}")
        sys.exit(1)

    # Export features dataset
    logger.info(f"Saving feature-enriched dataset to: {output_path}")
    enriched_df.to_csv(output_path, index=False)

    # Generate diagnostic report
    logger.info("Compiling feature engineering diagnostic metrics")
    
    total_records = len(enriched_df)
    heatwaves_detected = int(enriched_df["heatwave_indicator"].sum())
    droughts_detected = int(enriched_df["drought_indicator"].sum())
    
    # Calculate key feature summaries
    feature_columns = [
        "temp_range", "rainfall_roll_avg_7d", "rainfall_roll_avg_30d",
        "temp_roll_avg_7d", "temp_roll_avg_30d", "monthly_rainfall_total",
        "monthly_temp_avg", "climate_anomaly_score"
    ]
    
    summaries: Dict[str, Dict[str, float]] = {}
    for col in feature_columns:
        if col in enriched_df.columns:
            # Drop NaNs for valid stats
            valid_data = enriched_df[col].dropna()
            summaries[col] = {
                "mean": float(valid_data.mean()) if not valid_data.empty else 0.0,
                "min": float(valid_data.min()) if not valid_data.empty else 0.0,
                "max": float(valid_data.max()) if not valid_data.empty else 0.0,
                "null_count": int(enriched_df[col].isnull().sum())
            }

    report = {
        "total_records_processed": total_records,
        "features_generated": list(enriched_df.columns),
        "heatwave_events_count": heatwaves_detected,
        "drought_events_count": droughts_detected,
        "feature_diagnostics": summaries
    }

    # Save JSON report
    report_path = os.path.join(reports_dir, "feature_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)
    logger.info(f"Feature diagnostics report written to: {report_path}")

    print("=================================================================")
    print("Climate Feature Engineering Engine Completed Successfully!")
    print(f"Output File: {output_path}")
    print(f"Diagnostic Report: {report_path}")
    print(f"Total Rows: {total_records}")
    print(f"Heatwaves Detected: {heatwaves_detected} | Droughts Detected: {droughts_detected}")
    print("=================================================================")


if __name__ == "__main__":
    run_feature_generation()
