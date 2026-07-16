from typing import Dict, Any, List

class RecommendationEngine:
    """
    Recommendation Engine (Module 3 – Phase 3.6).
    Analyses dimension scores and produces prioritized corrective action guidance.
    """

    THRESHOLDS = {
        "CRITICAL": 60.0,
        "WARNING":  85.0,
        "OK":       95.0,
    }

    @staticmethod
    def _priority(score: float) -> str:
        if score < RecommendationEngine.THRESHOLDS["CRITICAL"]:
            return "CRITICAL"
        elif score < RecommendationEngine.THRESHOLDS["WARNING"]:
            return "WARNING"
        elif score < RecommendationEngine.THRESHOLDS["OK"]:
            return "REVIEW"
        return "OK"

    @staticmethod
    def generate(dimension_scores: Dict[str, float], details: Dict[str, Any]) -> List[Dict[str, Any]]:
        recs = []

        # Repository completeness
        if dimension_scores.get("repository_completeness", 100) < 100:
            missing = details.get("repository", {}).get("missing_profiles", [])
            recs.append({
                "priority": "CRITICAL",
                "dimension": "Repository Completeness",
                "issue": f"Missing profiles: {', '.join(missing)}",
                "action": "Re-run the relevant Module 3 phase engines to regenerate missing outputs.",
            })

        # Feature completeness
        feat_score = dimension_scores.get("feature_completeness", 100)
        if feat_score < 100:
            empty = details.get("features", {}).get("empty_features", [])
            recs.append({
                "priority": RecommendationEngine._priority(feat_score),
                "dimension": "Feature Completeness",
                "issue": f"Empty or unavailable feature sets: {', '.join(empty) if empty else 'some features unavailable'}",
                "action": "Re-run Phase 3.2 Feature Engineering with active Twin data.",
            })

        # Spatial coverage
        spatial_score = dimension_scores.get("spatial_coverage", 100)
        if spatial_score < 80:
            missing_d = details.get("spatial", {}).get("missing_districts", [])
            recs.append({
                "priority": RecommendationEngine._priority(spatial_score),
                "dimension": "Spatial Coverage",
                "issue": f"Missing districts ({len(missing_d)}): {', '.join(missing_d[:5])}{'...' if len(missing_d) > 5 else ''}",
                "action": "Increase grid resolution in Module 2 or register additional grid cells covering missing districts.",
            })

        # Temporal freshness
        temporal_score = dimension_scores.get("temporal_coverage", 100)
        if temporal_score < 100:
            issues = details.get("temporal", {}).get("issues", [])
            recs.append({
                "priority": RecommendationEngine._priority(temporal_score),
                "dimension": "Temporal Coverage",
                "issue": "; ".join(issues) if issues else "Snapshot may be stale or missing lineage.",
                "action": "Trigger a fresh repository build via the ClimateRepositoryManager.",
            })

        # Metadata integrity
        meta_score = dimension_scores.get("metadata_integrity", 100)
        if meta_score < 100:
            missing_k = details.get("metadata", {}).get("missing_keys", [])
            recs.append({
                "priority": RecommendationEngine._priority(meta_score),
                "dimension": "Metadata Integrity",
                "issue": f"Missing metadata keys: {', '.join(missing_k)}",
                "action": "Update repository_manager.py metadata block to include all required fields.",
            })

        # If everything is fine, add a positive confirmation
        if not recs:
            recs.append({
                "priority": "OK",
                "dimension": "All Dimensions",
                "issue": "No issues detected.",
                "action": "Climate Intelligence Repository is fully ready for Module 4 AI Prediction.",
            })

        return recs
