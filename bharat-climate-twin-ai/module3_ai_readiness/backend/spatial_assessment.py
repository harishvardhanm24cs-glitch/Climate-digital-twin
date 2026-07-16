from typing import Dict, Any, List
from module3_ai_readiness.backend.readiness_config import TAMIL_NADU_DISTRICTS

class SpatialReadinessAssessment:
    """Assess spatial coverage of Tamil Nadu districts in climate intelligence outputs."""

    @staticmethod
    def assess(district_snapshot: Dict[str, Any]) -> Dict[str, Any]:
        # district_snapshot is the 'districts' dict from indices or anomalies repository
        covered = list(district_snapshot.keys()) if district_snapshot else []
        missing = [d for d in TAMIL_NADU_DISTRICTS if d not in covered]

        total = len(TAMIL_NADU_DISTRICTS)
        found = total - len(missing)
        score = round((found / total) * 100.0, 2)

        district_status = {}
        for d in TAMIL_NADU_DISTRICTS:
            district_status[d] = "COVERED" if d in covered else "MISSING"

        return {
            "covered_districts": covered,
            "missing_districts": missing,
            "district_status": district_status,
            "total_expected": total,
            "total_covered": found,
            "score": score,
            "status": "PASS" if score >= 80.0 else "DEGRADED"
        }
