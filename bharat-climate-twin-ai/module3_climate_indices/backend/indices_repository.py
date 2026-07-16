import os
import json
from typing import Dict, Any
from module3_climate_indices.backend.indices_config import REPORTS_DIR, GLOBAL_REPORTS_DIR
from module3_climate_indices.backend.indices_serializer import IndicesJSONEncoder
from module3_climate_indices.backend.indices_logger import setup_indices_logger

logger = setup_indices_logger("indices_repository")


class IndicesRepository:
    """
    Indices Repository (Module 3 – Phase 3.3).
    Persists rainfall, temperature, regional comparison, and statistics JSON reports.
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
            json.dump(data, f, cls=IndicesJSONEncoder, indent=4)

        # 2. Save globally
        global_path = os.path.join(self.global_reports_dir, filename)
        with open(global_path, "w", encoding="utf-8") as f:
            json.dump(data, f, cls=IndicesJSONEncoder, indent=4)

        logger.info(f"Indices persisted successfully → [{local_path}] & [{global_path}]")
        return local_path

    def save_climate_indices(self, data: Dict[str, Any]) -> str:
        return self._save_file("climate_indices.json", data)

    def save_rainfall_indices(self, data: Dict[str, Any]) -> str:
        return self._save_file("rainfall_indices.json", data)

    def save_temperature_indices(self, data: Dict[str, Any]) -> str:
        return self._save_file("temperature_indices.json", data)

    def save_district_indices(self, data: Dict[str, Any]) -> str:
        return self._save_file("district_indices.json", data)

    def save_statistics(self, data: Dict[str, Any]) -> str:
        return self._save_file("climate_index_statistics.json", data)
