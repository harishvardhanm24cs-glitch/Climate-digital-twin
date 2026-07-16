from typing import Dict, Any

class RepositoryValidator:
    """
    Repository Validator (Module 3 – Phase 3.5).
    Verifies that the compiled snapshots conform to required schemas.
    """

    @staticmethod
    def validate_snapshot(snapshot: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate fields of repository snapshot payload.
        """
        errors = []
        
        # Verify required profiles exist
        for key in ["analysis", "features", "indices", "anomalies", "metadata"]:
            if key not in snapshot:
                errors.append(f"Missing required profile block: {key}")

        if not errors:
            meta = snapshot.get("metadata", {})
            for key in ["version", "timestamp", "lineage"]:
                if key not in meta:
                    errors.append(f"Missing required metadata key: {key}")

        status = "FAIL" if errors else "PASS"

        return {
            "validation_status": status,
            "errors": errors,
            "details": ["All scientific intelligence datasets conform to schema specifications."] if not errors else errors
        }
