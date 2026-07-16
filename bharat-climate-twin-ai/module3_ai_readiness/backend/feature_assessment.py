from typing import Dict, Any
from module3_ai_readiness.backend.readiness_config import REQUIRED_FEATURE_KEYS

class FeatureCompletenessAssessment:
    """Assess whether all required AI-ready feature categories are present and non-empty."""

    @staticmethod
    def assess(features_snapshot: Dict[str, Any]) -> Dict[str, Any]:
        results = {}
        missing = []
        empty = []

        for key in REQUIRED_FEATURE_KEYS:
            profile = features_snapshot.get(key)
            present = profile is not None
            non_empty = present and bool(profile) and profile.get("status") != "unavailable"
            results[key] = {
                "present": present,
                "non_empty": non_empty,
                "status": "OK" if non_empty else ("EMPTY" if present else "MISSING")
            }
            if not present:
                missing.append(key)
            elif not non_empty:
                empty.append(key)

        total = len(REQUIRED_FEATURE_KEYS)
        ok_count = sum(1 for v in results.values() if v["status"] == "OK")
        score = round((ok_count / total) * 100.0, 2)

        return {
            "features": results,
            "missing_features": missing,
            "empty_features": empty,
            "score": score,
            "status": "PASS" if score >= 90.0 else "DEGRADED"
        }
