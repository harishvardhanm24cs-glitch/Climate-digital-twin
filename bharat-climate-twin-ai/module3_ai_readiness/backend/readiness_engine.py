import os
import sys
import datetime
from typing import Dict, Any

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from module3_ai_readiness.backend.quality_assessment import RepositoryQualityAssessment
from module3_ai_readiness.backend.feature_assessment import FeatureCompletenessAssessment
from module3_ai_readiness.backend.spatial_assessment import SpatialReadinessAssessment
from module3_ai_readiness.backend.temporal_assessment import TemporalReadinessAssessment
from module3_ai_readiness.backend.metadata_assessment import MetadataIntegrityAssessment
from module3_ai_readiness.backend.readiness_validator import ReadinessValidator
from module3_ai_readiness.backend.recommendation_engine import RecommendationEngine
from module3_ai_readiness.backend.readiness_repository import ReadinessRepository
from module3_ai_readiness.backend.readiness_config import SCORE_WEIGHTS
from module3_ai_readiness.backend.readiness_logger import setup_readiness_logger

logger = setup_readiness_logger("readiness_engine")


class ClimateReadinessEngine:
    """
    Climate Readiness Assessment Engine (Module 3 – Phase 3.6).
    Validates that the Climate Intelligence Repository is production-ready for AI forecasting.
    """

    def __init__(self, snapshot: Dict[str, Any]):
        self.snapshot = snapshot
        self.repo = ReadinessRepository()

    def run_assessment(self) -> Dict[str, Any]:
        logger.info("Starting AI Readiness Assessment pipeline...")
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat() + "Z"

        # 1. Repository quality / completeness
        repo_quality = RepositoryQualityAssessment.assess(self.snapshot)
        self.repo.save_repository_quality(repo_quality)

        # 2. Feature completeness
        feat_quality = FeatureCompletenessAssessment.assess(
            self.snapshot.get("features") or {}
        )
        self.repo.save_feature_quality(feat_quality)

        # 3. Spatial coverage – derive district set from indices or anomalies
        districts_data = {}
        indices = self.snapshot.get("indices") or {}
        if isinstance(indices.get("district"), dict):
            districts_data = indices["district"].get("districts", {})
        elif isinstance(self.snapshot.get("anomalies"), dict):
            anom = self.snapshot["anomalies"].get("district") or {}
            districts_data = anom.get("districts", {})
        spatial = SpatialReadinessAssessment.assess(districts_data)
        self.repo.save_spatial_readiness(spatial)

        # 4. Temporal coverage
        temporal = TemporalReadinessAssessment.assess(
            self.snapshot.get("metadata") or {}
        )
        self.repo.save_temporal_readiness(temporal)

        # 5. Metadata integrity
        meta_integrity = MetadataIntegrityAssessment.assess(
            self.snapshot.get("metadata") or {}
        )

        # 6. Composite AI Readiness Score (weighted)
        dim_scores = {
            "repository_completeness": repo_quality["score"],
            "feature_completeness":    feat_quality["score"],
            "quality_score":           repo_quality["score"],   # proxy
            "temporal_coverage":       temporal["score"],
            "spatial_coverage":        spatial["score"],
            "metadata_integrity":      meta_integrity["score"],
        }
        composite = sum(
            dim_scores[k] * w for k, w in SCORE_WEIGHTS.items()
        )
        ai_readiness_score = round(composite, 2)

        # 7. Final gate validation
        gate = ReadinessValidator.validate(dim_scores)
        logger.info(f"Gate validation status: {gate['status']}")

        # 8. Recommendations
        details = {
            "repository": repo_quality,
            "features": feat_quality,
            "spatial": spatial,
            "temporal": temporal,
            "metadata": meta_integrity,
        }
        recs = RecommendationEngine.generate(dim_scores, details)
        self.repo.save_recommendations(recs)

        # 9. Build and persist AI readiness report
        report = {
            "timestamp": ts,
            "ai_readiness_score": ai_readiness_score,
            "dimension_scores": dim_scores,
            "gate": gate,
            "repository_quality": repo_quality,
            "feature_quality": feat_quality,
            "spatial_readiness": spatial,
            "temporal_readiness": temporal,
            "metadata_integrity": meta_integrity,
            "recommendations": recs,
        }
        self.repo.save_ai_readiness_report(report)
        logger.info(f"AI Readiness Score: {ai_readiness_score}%  |  Gate: {gate['status']}")
        logger.info("Climate Readiness Assessment completed.")
        return report


# ─── Standalone demo ─────────────────────────────────────────
import time

def run_standalone_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    steps = [
        "Loading Climate Intelligence Repository...",
        "Assessing Repository Quality...",
        "Assessing Feature Completeness...",
        "Assessing Spatial Coverage...",
        "Assessing Temporal Coverage...",
        "Calculating AI Readiness Score...",
        "Generating Recommendations...",
        "Generating Reports...",
        "Climate Readiness Assessment Ready",
    ]
    for s in steps:
        print(s)
        time.sleep(0.1)


if __name__ == "__main__":
    run_standalone_demo()
