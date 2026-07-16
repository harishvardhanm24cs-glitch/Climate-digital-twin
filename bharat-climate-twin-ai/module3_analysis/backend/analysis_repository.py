import os
import json
from typing import Dict, Any
from module3_analysis.backend.analysis_config import DATA_DIR, REPORTS_DIR
from module3_analysis.backend.analysis_serializer import AnalysisJSONEncoder
from module3_analysis.backend.analysis_logger import setup_analysis_logger

logger = setup_analysis_logger("analysis_repository")


class AnalysisRepository:
    """
    Analysis Repository (Module 3 – Phase 3.1).
    Persists statistical, regional, seasonal, and trend climate reports.
    """

    def __init__(self, data_dir: str = DATA_DIR, reports_dir: str = REPORTS_DIR):
        self.data_dir = data_dir
        self.reports_dir = reports_dir
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)

    def _save_file(self, filename: str, data: Any) -> str:
        """Save JSON data to both local data folder and global reports folder."""
        # 1. Save locally
        local_path = os.path.join(self.data_dir, filename)
        with open(local_path, "w", encoding="utf-8") as f:
            json.dump(data, f, cls=AnalysisJSONEncoder, indent=4)

        # 2. Save globally
        global_path = os.path.join(self.reports_dir, filename)
        with open(global_path, "w", encoding="utf-8") as f:
            json.dump(data, f, cls=AnalysisJSONEncoder, indent=4)

        logger.info(f"Report persisted successfully → [{local_path}] & [{global_path}]")
        return local_path

    def save_analysis_report(self, report: Dict[str, Any]) -> str:
        return self._save_file("analysis_report.json", report)

    def save_regional_statistics(self, stats: Dict[str, Any]) -> str:
        return self._save_file("regional_statistics.json", stats)

    def save_seasonal_statistics(self, stats: Dict[str, Any]) -> str:
        return self._save_file("seasonal_statistics.json", stats)

    def save_trend_statistics(self, stats: Dict[str, Any]) -> str:
        return self._save_file("trend_statistics.json", stats)

    def save_analysis_summary(self, summary: Dict[str, Any]) -> str:
        return self._save_file("analysis_summary.json", summary)
