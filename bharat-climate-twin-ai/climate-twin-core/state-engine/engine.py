import os
import json
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime

from database.connector import PostgreSQLConnector
from database.services.query_service import ClimateGridQueryService
from prediction import AIPredictionLayer



# Setup logger
import logging
logger = logging.getLogger("climate_data_pipeline")


class DigitalTwinStateEngine:
    """
    Core state engine of the Bharat Climate Twin AI.
    Tracks spatial states, registers prediction models, and handles JSON exports.
    """

    def __init__(self, query_service: Optional[ClimateGridQueryService] = None):
        self.query_service = query_service or ClimateGridQueryService()
        self.connector = self.query_service.connector
        
        self.current_state: pd.DataFrame = pd.DataFrame()
        self.historical_state: pd.DataFrame = pd.DataFrame()
        self.prediction_layers: List[AIPredictionLayer] = []

    def load_current_state(self, date: str) -> bool:
        """
        Loads the daily spatial grid cell climate snapshot from PostgreSQL database.
        """
        logger.info(f"Loading current spatial climate state snapshot for date: {date}")
        try:
            df = self.query_service.get_by_date(date)
            if df.empty:
                logger.warning(f"No database records found for date {date}. Current state remains uninitialized.")
                return False
            
            # Map standard columns to ensure compliance
            self.current_state = df[[
                "grid_id", "date", "latitude", "longitude", 
                "rainfall", "max_temperature", "min_temperature", 
                "temperature_range", "risk_score", "geom_wkt"
            ]].copy()
            logger.info(f"Loaded current state for {len(self.current_state)} grid cells.")
            return True
        except Exception as e:
            logger.error(f"Failed to load current state snapshot: {str(e)}")
            return False

    def load_historical_state(self, start_date: str, end_date: str) -> bool:
        """
        Loads chronological time-series observations for all spatial grid cells.
        """
        logger.info(f"Loading historical climate records timeline between {start_date} and {end_date}")
        query = """
            SELECT id, grid_id, date, latitude, longitude, rainfall, max_temperature, min_temperature, 
                   temperature_range, risk_score, geom_wkt
            FROM public.climate_grid
            WHERE date BETWEEN %s AND %s
            ORDER BY date ASC, grid_id ASC;
        """
        try:
            with self.connector.get_connection() as conn:
                df = pd.read_sql_query(query, conn, params=(start_date, end_date))
                
            if df.empty:
                logger.warning("No historical database records found within the requested range.")
                return False
                
            self.historical_state = df
            logger.info(f"Loaded historical state timeline containing {len(self.historical_state)} records.")
            return True
        except Exception as e:
            logger.error(f"Failed to load historical state timeline: {str(e)}")
            return False

    def register_prediction_layer(self, layer: AIPredictionLayer):
        """
        Attaches a pluggable AI forecasting engine.
        Allows Strategy patterns to execute without modifying engine core files.
        """
        self.prediction_layers.append(layer)
        logger.info(f"Registered prediction layer: {layer.__class__.__name__}")

    def run_forecast_simulation(self, steps: int) -> Dict[str, pd.DataFrame]:
        """
        Executes all registered AI layers on the active current state to project future states.
        Returns a dict mapping each prediction model name to its forecasted DataFrame.
        """
        if self.current_state.empty:
            raise ValueError("Cannot run forecast simulation. Current state is not loaded.")
            
        if not self.prediction_layers:
            logger.warning("No AI prediction layers registered. Simulation aborted.")
            return {}

        forecast_results = {}
        for layer in self.prediction_layers:
            layer_name = layer.__class__.__name__
            try:
                forecast_df = layer.predict(self.current_state, steps)
                forecast_results[layer_name] = forecast_df
                logger.info(f"Forecast simulation completed for layer: {layer_name}")
            except Exception as e:
                logger.error(f"Prediction layer '{layer_name}' failed to execute: {str(e)}")
                
        return forecast_results

    def generate_current_state_json(self, output_path: str):
        """
        Exports the current spatial state snapshot in an optimized format for front-end rendering.
        """
        if self.current_state.empty:
            logger.warning("Current state is empty. Export aborted.")
            return

        logger.info(f"Exporting current state snapshot JSON to: {output_path}")
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Format grids structure
        grids_list = []
        for _, row in self.current_state.iterrows():
            grids_list.append({
                "grid_id": row["grid_id"],
                "latitude": float(row["latitude"]),
                "longitude": float(row["longitude"]),
                "date": str(row["date"]),
                "rainfall_mm": float(row["rainfall"]) if pd.notnull(row["rainfall"]) else 0.0,
                "max_temp_c": float(row["max_temperature"]) if pd.notnull(row["max_temperature"]) else 0.0,
                "min_temp_c": float(row["min_temperature"]) if pd.notnull(row["min_temperature"]) else 0.0,
                "temp_range_c": float(row["temperature_range"]) if pd.notnull(row["temperature_range"]) else 0.0,
                "environmental_risk_score": float(row["risk_score"]),
                "geom_wkt": row["geom_wkt"]
            })

        state_data = {
            "meta": {
                "engine_version": "1.0",
                "compiled_at": datetime.utcnow().isoformat() + "Z",
                "snapshot_date": str(self.current_state["date"].iloc[0]),
                "total_grid_cells": len(grids_list)
            },
            "grids": grids_list
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(state_data, f, indent=4)
        logger.info("Current state snapshot JSON written successfully.")

    def generate_historical_state_json(self, output_path: str):
        """
        Exports historical time-series timeline grouped by date for map time-slider playback.
        """
        if self.historical_state.empty:
            logger.warning("Historical state is empty. Export aborted.")
            return

        logger.info(f"Exporting historical state timeline JSON to: {output_path}")
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Group data by date
        grouped = self.historical_state.groupby("date")
        timeline_dict = {}

        for date, group_df in grouped:
            date_str = str(date)
            grids_list = []
            for _, row in group_df.iterrows():
                grids_list.append({
                    "grid_id": row["grid_id"],
                    "latitude": float(row["latitude"]),
                    "longitude": float(row["longitude"]),
                    "rainfall_mm": float(row["rainfall"]) if pd.notnull(row["rainfall"]) else 0.0,
                    "max_temp_c": float(row["max_temperature"]) if pd.notnull(row["max_temperature"]) else 0.0,
                    "min_temp_c": float(row["min_temperature"]) if pd.notnull(row["min_temperature"]) else 0.0,
                    "temp_range_c": float(row["temperature_range"]) if pd.notnull(row["temperature_range"]) else 0.0,
                    "environmental_risk_score": float(row["risk_score"])
                })
            timeline_dict[date_str] = grids_list

        historical_data = {
            "meta": {
                "engine_version": "1.0",
                "compiled_at": datetime.utcnow().isoformat() + "Z",
                "start_date": str(self.historical_state["date"].min()),
                "end_date": str(self.historical_state["date"].max()),
                "total_reporting_days": len(timeline_dict)
            },
            "timeline": timeline_dict
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(historical_data, f, indent=4)
        logger.info("Historical state timeline JSON written successfully.")
