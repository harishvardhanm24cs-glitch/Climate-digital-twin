import os
import json
from typing import Dict, Any
from module3_climate_anomalies.backend.anomaly_config import REPORTS_DIR, GLOBAL_REPORTS_DIR
from module3_climate_anomalies.backend.anomaly_serializer import AnomalyJSONEncoder
from module3_climate_anomalies.backend.anomaly_logger import setup_anomaly_logger

logger = setup_anomaly_logger("anomaly_repository")


class AnomalyRepository:
    """
    Anomaly Repository (Module 3 – Phase 3.4).
    Persists rainfall, temperature, regional, summary, and statistics JSON reports.
    """

    def __init__(self, reports_dir: str = REPORTS_DIR, global_reports_dir: str = GLOBAL_REPORTS_DIR):
        self.reports_dir = reports_dir
        self.global_reports_dir = global_reports_dir
        os.makedirs(self.reports_dir, exist_ok=True)
        os.makedirs(self.global_reports_dir, exist_ok=True)

    def _save_file(self, filename: str, data: Any) -> str:
        # 1. Save locally
        local_path = os.path.join(self.reports_dir, filename)
        with open(local_path, "w", encoding="utf-8") as f:
            json.dump(data, f, cls=AnomalyJSONEncoder, indent=4)

        # 2. Save globally
        global_path = os.path.join(self.global_reports_dir, filename)
        with open(global_path, "w", encoding="utf-8") as f:
            json.dump(data, f, cls=AnomalyJSONEncoder, indent=4)

        logger.info(f"Anomaly report persisted successfully → [{local_path}] & [{global_path}]")
        return local_path

    def save_rainfall_anomalies(self, data: Dict[str, Any]) -> str:
        return self._save_file("rainfall_anomalies.json", data)

    def save_temperature_anomalies(self, data: Dict[str, Any]) -> str:
        return self._save_file("temperature_anomalies.json", data)

    def save_district_anomalies(self, data: Dict[str, Any]) -> str:
        return self._save_file("district_anomalies.json", data)

    def save_anomaly_summary(self, data: Dict[str, Any]) -> str:
        return self._save_file("anomaly_summary.json", data)

    def save_statistics(self, data: Dict[str, Any]) -> str:
        return self._save_file("anomaly_statistics.json", data)
