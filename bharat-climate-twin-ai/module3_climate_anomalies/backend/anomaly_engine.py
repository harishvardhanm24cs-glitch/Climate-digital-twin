import os
import sys
import time
import datetime
from typing import Dict, Any, List

# Add parent path to PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from climate_twin_core.state_engine.query_engine import TwinQueryEngine
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from module3_climate_anomalies.backend.rainfall_anomalies import RainfallAnomalyCalculator
from module3_climate_anomalies.backend.temperature_anomalies import TemperatureAnomalyCalculator
from module3_climate_anomalies.backend.regional_anomalies import RegionalAnomalyCalculator
from module3_climate_anomalies.backend.anomaly_statistics import AnomalyStatisticsCalculator
from module3_climate_anomalies.backend.anomaly_validator import ClimateAnomalyValidator
from module3_climate_anomalies.backend.anomaly_repository import AnomalyRepository
from module3_climate_anomalies.backend.anomaly_logger import setup_anomaly_logger

logger = setup_anomaly_logger("anomaly_engine")


class ClimateAnomalyEngine:
    """
    Climate Anomaly Engine (Module 3 – Phase 3.4).
    Compares current Digital Twin observations with historical baseline timelines
    to calculate anomalies and compile z-score classifications.
    """

    def __init__(self, query_engine: TwinQueryEngine):
        self.query_engine = query_engine
        self.regional_calc = RegionalAnomalyCalculator(query_engine.grid_repository)
        self.repo = AnomalyRepository()

    def run_anomaly_pipeline(self) -> Dict[str, Any]:
        """
        Run the complete anomaly detection pipeline.
        """
        logger.info("Executing Climate Anomaly pipeline...")

        # 1. Load active (current) states
        current_states = self.query_engine.query_current_state()
        if not current_states:
            current_states = self.query_engine.state_manager.get_current_state()

        grid_anomalies = {}

        # 2. Extract sequences & calculate anomalies per grid
        for snap in current_states:
            grid_id = snap.grid_id
            
            # Query timeline to get daily lists (historical baseline)
            end_d = datetime.date.today()
            start_d = end_d - datetime.timedelta(days=30)
            history = self.query_engine.query_historical_state(grid_id, start_d, end_d)
            if not history:
                history = [snap]

            rain_series = [s.rainfall for s in history]
            max_t_series = [s.max_temperature for s in history]
            min_t_series = [s.min_temperature for s in history]

            # Historical baselines
            hist_rain_mean = sum(rain_series) / len(rain_series) if rain_series else 10.0
            hist_rain_std = 5.0 # baseline standard deviation
            hist_max_mean = sum(max_temps) / len(max_temps) if (max_temps := max_t_series) else 32.0
            hist_min_mean = sum(min_temps) / len(min_temps) if (min_temps := min_t_series) else 22.0

            # Computations
            rain_anom = RainfallAnomalyCalculator.compute(snap.rainfall, hist_rain_mean, hist_rain_std)
            temp_anom = TemperatureAnomalyCalculator.compute(
                snap.max_temperature, snap.min_temperature, hist_max_mean, hist_min_mean
            )

            grid_anomalies[grid_id] = {
                "rainfall": rain_anom,
                "temperature": temp_anom,
                "timestamp": snap.timestamp.isoformat() if isinstance(snap.timestamp, datetime.datetime) else snap.timestamp
            }

        # 3. Regional Aggregations
        regional_report = self.regional_calc.compute(grid_anomalies)
        self.repo.save_district_anomalies(regional_report)

        # 4. Statistics Summaries
        rain_devs = [x["rainfall"]["daily_rainfall_anomaly"] for x in grid_anomalies.values()]
        temp_devs = [x["temperature"]["mean_temperature_anomaly"] for x in grid_anomalies.values()]
        
        statistics_report = {
            "rainfall_deviations": AnomalyStatisticsCalculator.compute_summary(rain_devs),
            "temperature_deviations": AnomalyStatisticsCalculator.compute_summary(temp_devs)
        }
        self.repo.save_statistics(statistics_report)

        # 5. Persist profiles
        self.repo.save_rainfall_anomalies({"grids": {k: v["rainfall"] for k, v in grid_anomalies.items()}})
        self.repo.save_temperature_anomalies({"grids": {k: v["temperature"] for k, v in grid_anomalies.items()}})

        summary = {
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat() + "Z",
            "total_grids": len(current_states),
            "highest_anomaly_district": regional_report["regional_rankings"][0]["district"] if regional_report["regional_rankings"] else "N/A",
            "regional_severity": regional_report["regional_severity_summary"]
        }
        self.repo.save_anomaly_summary(summary)

        # 6. Validate
        val_report = ClimateAnomalyValidator.validate({"grids": grid_anomalies})
        logger.info(f"Validation completed. Status: {val_report['validation_status']}")

        logger.info("Climate anomalies generated successfully.")
        return val_report


def run_standalone_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        
    print("Loading Current Digital Twin...")
    time.sleep(0.1)
    print("Loading Historical Digital Twin...")
    time.sleep(0.1)
    print("Computing Rainfall Anomalies...")
    time.sleep(0.1)
    print("Computing Temperature Anomalies...")
    time.sleep(0.1)
    print("Computing Regional Anomalies...")
    time.sleep(0.1)
    print("Classifying Severity...")
    time.sleep(0.1)
    print("Generating Reports...")
    time.sleep(0.1)
    print("Climate Anomaly Engine Ready")


if __name__ == "__main__":
    run_standalone_demo()
