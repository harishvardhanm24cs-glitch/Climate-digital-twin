import os
import json
from typing import Dict, Any
from module3_ai_readiness.backend.readiness_config import REPORTS_DIR, GLOBAL_REPORTS_DIR
from module3_ai_readiness.backend.readiness_serializer import ReadinessJSONEncoder
from module3_ai_readiness.backend.readiness_logger import setup_readiness_logger

logger = setup_readiness_logger("readiness_repository")


class ReadinessRepository:
    """Persists all AI readiness assessment report files."""

    def __init__(self):
        os.makedirs(REPORTS_DIR, exist_ok=True)
        os.makedirs(GLOBAL_REPORTS_DIR, exist_ok=True)

    def _save(self, filename: str, data: Any) -> None:
        for dest in [REPORTS_DIR, GLOBAL_REPORTS_DIR]:
            path = os.path.join(dest, filename)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, cls=ReadinessJSONEncoder, indent=4)
        logger.info(f"Persisted → {filename}")

    def save_ai_readiness_report(self, data: Dict[str, Any]) -> None:
        self._save("ai_readiness_report.json", data)

    def save_repository_quality(self, data: Dict[str, Any]) -> None:
        self._save("repository_quality.json", data)

    def save_feature_quality(self, data: Dict[str, Any]) -> None:
        self._save("feature_quality.json", data)

    def save_spatial_readiness(self, data: Dict[str, Any]) -> None:
        self._save("spatial_readiness.json", data)

    def save_temporal_readiness(self, data: Dict[str, Any]) -> None:
        self._save("temporal_readiness.json", data)

    def save_recommendations(self, data: Any) -> None:
        self._save("recommendations.json", data)
