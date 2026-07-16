import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from module3_ai_readiness.backend.readiness_engine import ClimateReadinessEngine
from module3_ai_readiness.backend.readiness_logger import setup_readiness_logger
from module3_ai_readiness.backend.readiness_config import GLOBAL_REPORTS_DIR

logger = setup_readiness_logger("readiness_manager")


class ClimateReadinessManager:
    """
    Climate Readiness Manager (Module 3 – Phase 3.6).
    Loads repository outputs (from Phase 3.5) and drives the full assessment pipeline.
    """

    REPO_FILES = {
        "analysis":  "current_analysis.json",
        "features":  "current_features.json",
        "indices":   "current_indices.json",
        "anomalies": "current_anomalies.json",
        "metadata":  "repository_metadata.json",
    }

    def _load(self, filename: str) -> dict:
        path = os.path.join(GLOBAL_REPORTS_DIR, filename)
        if not os.path.exists(path):
            logger.warning(f"Upstream file not found: {path}")
            return {}
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def run(self) -> dict:
        snapshot = {k: self._load(v) for k, v in self.REPO_FILES.items()}
        engine = ClimateReadinessEngine(snapshot=snapshot)
        return engine.run_assessment()


if __name__ == "__main__":
    mgr = ClimateReadinessManager()
    report = mgr.run()
    score = report.get("ai_readiness_score", 0)
    gate = report.get("gate", {}).get("status", "UNKNOWN")
    print(f"\nAI Readiness Score : {score}%")
    print(f"Gate Status        : {gate}")
