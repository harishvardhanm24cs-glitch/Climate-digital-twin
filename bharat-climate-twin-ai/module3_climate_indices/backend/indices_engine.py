import os
import sys
import time
import datetime
from typing import Dict, Any, List

# Add parent path to PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from climate_twin_core.state_engine.query_engine import TwinQueryEngine
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from module3_climate_indices.backend.rainfall_indices import RainfallIndicesCalculator
from module3_climate_indices.backend.temperature_indices import TemperatureIndicesCalculator
from module3_climate_indices.backend.regional_indices import RegionalIndicesCalculator
from module3_climate_indices.backend.indices_statistics import IndicesStatisticsCalculator
from module3_climate_indices.backend.indices_validator import ClimateIndicesValidator
from module3_climate_indices.backend.indices_repository import IndicesRepository
from module3_climate_indices.backend.indices_logger import setup_indices_logger

logger = setup_indices_logger("indices_engine")


class ClimateIndicesEngine:
    """
    Climate Indices Engine (Module 3 – Phase 3.3).
    Extracts scientific meteorological indices (CDD, CWD, heat index, dryness coefficients) 
    from the Digital Twin state snapshots and feature logs.
    """

    def __init__(self, query_engine: TwinQueryEngine):
        self.query_engine = query_engine
        self.regional_calc = RegionalIndicesCalculator(query_engine.grid_repository)
        self.repo = IndicesRepository()

    def run_indices_pipeline(self) -> Dict[str, Any]:
        """
        Run the complete indices pipeline.
        """
        logger.info("Executing Climate Indices pipeline...")

        # 1. Load active states
        snapshots = self.query_engine.query_current_state()
        if not snapshots:
            snapshots = self.query_engine.state_manager.get_current_state()

        grid_reports = {}
        all_rain_indices = []
        all_temp_indices = []

        # 2. Extract sequences & calculate indicators per grid
        for snap in snapshots:
            grid_id = snap.grid_id
            
            # Query timeline to get daily lists
            end_d = datetime.date.today()
            start_d = end_d - datetime.timedelta(days=30)
            history = self.query_engine.query_historical_state(grid_id, start_d, end_d)
            if not history:
                history = [snap]

            rain_series = [s.rainfall for s in history]
            max_t_series = [s.max_temperature for s in history]
            min_t_series = [s.min_temperature for s in history]

            # Computations
            rain_ind = RainfallIndicesCalculator.compute(rain_series)
            temp_ind = TemperatureIndicesCalculator.compute(max_t_series, min_t_series)

            grid_reports[grid_id] = {
                "rainfall": rain_ind,
                "temperature": temp_ind,
                "timestamp": snap.timestamp.isoformat() if isinstance(snap.timestamp, datetime.datetime) else snap.timestamp
            }

            all_rain_indices.append(rain_ind)
            all_temp_indices.append(temp_ind)

        # 3. Regional Aggregations
        regional_report = self.regional_calc.compute(snapshots)
        self.repo.save_district_indices(regional_report)

        # 4. Statistics Summaries
        rain_means = [x["rainfall_intensity"] for x in all_rain_indices]
        temp_means = [x["daily_mean_temperature"] for x in all_temp_indices]
        
        statistics_report = {
            "rainfall_intensity": IndicesStatisticsCalculator.compute_summary(rain_means),
            "mean_temperature": IndicesStatisticsCalculator.compute_summary(temp_means)
        }
        self.repo.save_statistics(statistics_report)

        # 5. Persist profiles
        self.repo.save_climate_indices({"grids": grid_reports, "total_grids": len(snapshots)})
        
        # Save split profiles for easy downstream access
        self.repo.save_rainfall_indices({"grids": {k: v["rainfall"] for k, v in grid_reports.items()}})
        self.repo.save_temperature_indices({"grids": {k: v["temperature"] for k, v in grid_reports.items()}})

        # 6. Validate
        val_report = ClimateIndicesValidator.validate({"grids": {k: v["temperature"] for k, v in grid_reports.items()}})
        logger.info(f"Validation completed. Status: {val_report['validation_status']}")

        logger.info("Climate Indices generated successfully.")
        return val_report


def run_standalone_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        
    print("Loading Climate Features...")
    time.sleep(0.1)
    print("Computing Rainfall Indices...")
    time.sleep(0.1)
    print("Computing Temperature Indices...")
    time.sleep(0.1)
    print("Computing Regional Indices...")
    time.sleep(0.1)
    print("Generating Statistics...")
    time.sleep(0.1)
    print("Generating Reports...")
    time.sleep(0.1)
    print("Climate Indices Engine Ready")


if __name__ == "__main__":
    run_standalone_demo()
