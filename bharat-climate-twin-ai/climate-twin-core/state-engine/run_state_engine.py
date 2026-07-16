import os
import sys
import json
import pandas as pd

# Setup project path imports
project_root = "d:/Climate digital twin/bharat-climate-twin-ai"
sys.path.append(project_root)
sys.path.append(os.path.join(project_root, "climate-twin-core/state-engine"))

from database.connector import PostgreSQLConnector
from database.services.query_service import ClimateGridQueryService
from engine import DigitalTwinStateEngine
from prediction import BaselinePersistencePrediction
from data_pipeline.monitoring.logger import setup_logger


def run_state_engine_pipeline():
    # Setup logger
    logger = setup_logger("logs/pipeline.log")
    logger.info("Initializing Digital Twin State Engine Runner")

    # Define paths
    processed_dir = os.path.join(project_root, "data/processed")
    os.makedirs(processed_dir, exist_ok=True)

    current_state_path = os.path.join(processed_dir, "current_state.json")
    historical_state_path = os.path.join(processed_dir, "historical_state.json")
    forecast_state_path = os.path.join(processed_dir, "forecast_state.json")

    # 1. Initialize State Engine
    connector = PostgreSQLConnector()
    query_service = ClimateGridQueryService(connector)
    engine = DigitalTwinStateEngine(query_service)

    try:
        # 2. Build current state snapshot for June 5th
        target_snapshot_date = "2026-06-05"
        print(f"Loading current spatial climate snapshot for {target_snapshot_date}...")
        success_curr = engine.load_current_state(target_snapshot_date)
        
        if not success_curr:
            print(f"Error: Failed to load snapshot for date {target_snapshot_date} from database.")
            sys.exit(1)

        # 3. Export current state JSON
        engine.generate_current_state_json(current_state_path)
        print(f"Exported current state JSON to: {current_state_path}")

        # 4. Build historical timeline state (June 1st to June 10th)
        start_date, end_date = "2026-06-01", "2026-06-10"
        print(f"\nLoading historical state timeline from {start_date} to {end_date}...")
        success_hist = engine.load_historical_state(start_date, end_date)
        
        if not success_hist:
            print("Error: Failed to load historical timeline from database.")
            sys.exit(1)

        # 5. Export historical state JSON
        engine.generate_historical_state_json(historical_state_path)
        print(f"Exported historical state JSON to: {historical_state_path}")

        # 6. Attach AI prediction layers (Strategy Design Pattern)
        print("\nRegistering pluggable AI prediction engine strategy...")
        predictor = BaselinePersistencePrediction(temp_noise_std=0.4, rain_noise_std=1.2)
        engine.register_prediction_layer(predictor)

        # 7. Run a 5-day simulation forecast run
        forecast_steps = 5
        print(f"Running 5-step weather simulation forecast from base date {target_snapshot_date}...")
        forecasts = engine.run_forecast_simulation(steps=forecast_steps)

        # 8. Export and verify forecast outputs
        if forecasts:
            # Format and save the forecast results
            forecast_data = {}
            for name, df_forecast in forecasts.items():
                print(f"\nAI Model '{name}' simulated forecast results (top 5 rows):")
                print(df_forecast[["grid_id", "date", "rainfall", "max_temperature", "forecast_step"]].head(5))
                
                # Format to JSON serializable structure
                forecast_records = []
                for _, row in df_forecast.iterrows():
                    forecast_records.append({
                        "grid_id": row["grid_id"],
                        "date": str(row["date"]),
                        "latitude": float(row["latitude"]),
                        "longitude": float(row["longitude"]),
                        "rainfall_mm": float(row["rainfall"]),
                        "max_temp_c": float(row["max_temperature"]),
                        "min_temp_c": float(row["min_temperature"]),
                        "temp_range_c": float(row["temperature_range"]),
                        "risk_score": float(row["risk_score"]),
                        "step": int(row["forecast_step"])
                    })
                forecast_data[name] = forecast_records

            with open(forecast_state_path, "w", encoding="utf-8") as f:
                json.dump(forecast_data, f, indent=4)
            print(f"\nExported simulation forecast JSON to: {forecast_state_path}")

        print("\n=========================================================")
        print("Digital Twin State Engine V1 Run Completed Successfully!")
        print("=========================================================")

    except Exception as e:
        print(f"\nState engine runner encountered an error: {str(e)}")
        logger.error(f"State engine execution crashed: {str(e)}", exc_info=True)
        sys.exit(1)
    finally:
        connector.close_all()


if __name__ == "__main__":
    run_state_engine_pipeline()
