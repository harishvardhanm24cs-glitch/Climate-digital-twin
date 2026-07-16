from typing import Dict, Any

class ReadinessValidator:
    """Final gate validator that confirms all assessment results are acceptable."""

    MINIMUM_SCORES = {
        "repository_completeness": 80.0,
        "feature_completeness":    80.0,
        "quality_score":           80.0,
        "temporal_coverage":       70.0,
        "spatial_coverage":        60.0,
        "metadata_integrity":      80.0,
    }

    @staticmethod
    def validate(scores: Dict[str, float]) -> Dict[str, Any]:
        violations = []
        checks = {}

        for dimension, minimum in ReadinessValidator.MINIMUM_SCORES.items():
            actual = scores.get(dimension, 0.0)
            passed = actual >= minimum
            checks[dimension] = {
                "actual": actual,
                "minimum": minimum,
                "passed": passed
            }
            if not passed:
                violations.append(f"{dimension}: {actual:.1f}% < required {minimum:.0f}%")

        gate_passed = len(violations) == 0
        return {
            "gate_passed": gate_passed,
            "status": "PASS" if gate_passed else "FAIL",
            "violations": violations,
            "checks": checks,
        }
