from typing import Dict, Any
from module3_ai_readiness.backend.readiness_config import REQUIRED_REPOSITORY_KEYS

class RepositoryQualityAssessment:
    """Assess whether all required intelligence profiles exist in the repository snapshot."""

    @staticmethod
    def assess(snapshot: Dict[str, Any]) -> Dict[str, Any]:
        results = {}
        missing = []

        for key in REQUIRED_REPOSITORY_KEYS:
            profile = snapshot.get(key)
            present = bool(profile)
            results[key] = {"present": present, "status": "OK" if present else "MISSING"}
            if not present:
                missing.append(key)

        total = len(REQUIRED_REPOSITORY_KEYS)
        found = total - len(missing)
        score = round((found / total) * 100.0, 2)

        return {
            "profiles": results,
            "missing_profiles": missing,
            "score": score,
            "status": "PASS" if score == 100.0 else "DEGRADED"
        }
