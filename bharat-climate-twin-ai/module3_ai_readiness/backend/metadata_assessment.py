from typing import Dict, Any

REQUIRED_METADATA_KEYS = ["version", "timestamp", "region", "lineage", "quality", "confidence", "source"]

class MetadataIntegrityAssessment:
    """Assess completeness and validity of repository metadata."""

    @staticmethod
    def assess(metadata: Dict[str, Any]) -> Dict[str, Any]:
        if not metadata:
            return {"score": 0.0, "status": "FAIL", "missing_keys": REQUIRED_METADATA_KEYS,
                    "details": {}, "issues": ["Metadata block is entirely absent."]}

        details = {}
        missing = []
        for key in REQUIRED_METADATA_KEYS:
            val = metadata.get(key)
            present = val is not None and val != ""
            details[key] = {"present": present, "value": str(val) if present else None}
            if not present:
                missing.append(key)

        total = len(REQUIRED_METADATA_KEYS)
        score = round(((total - len(missing)) / total) * 100.0, 2)

        return {
            "details": details,
            "missing_keys": missing,
            "score": score,
            "status": "PASS" if score == 100.0 else "DEGRADED"
        }
