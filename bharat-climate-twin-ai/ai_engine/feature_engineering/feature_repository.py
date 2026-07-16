from typing import List, Dict, Any, Optional
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from ai_engine.intelligence.intelligence_repository import ClimateIntelligenceRepository
from ai_engine.feature_engineering.feature_logger import get_feature_logger

logger = get_feature_logger("feature_repository")

class ClimateFeatureRepository:
    """
    Feature Engineering Repository Layer.
    Consumes ONLY normalized Digital Twin state snapshots from Phase 2C.1 ClimateIntelligenceRepository.
    Never interacts directly with SQL databases or raw CSV data sources.
    """
    def __init__(self, intel_repo: ClimateIntelligenceRepository):
        self.intel_repo = intel_repo

    def get_intelligence_snapshots(self) -> List[StateSnapshot]:
        """Fetches active observation state snapshots from Intelligence Repository."""
        try:
            snapshots = self.intel_repo.get_current_state()
            logger.info(f"Retrieved {len(snapshots)} intelligence state snapshot(s) for feature engineering.")
            return snapshots
        except Exception as e:
            logger.error(f"Failed to retrieve intelligence state snapshots: {str(e)}")
            raise
