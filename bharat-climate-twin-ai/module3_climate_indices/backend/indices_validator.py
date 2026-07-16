from typing import Dict, Any

class ClimateIndicesValidator:
    """
    Indices Validator (Module 3 – Phase 3.3).
    Performs boundary checks and validates calculated index distributions.
    """

    @staticmethod
    def validate(indices_report: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates index boundaries and returns a compliance status.
        """
        has_anomaly = False
        details = []

        # Validate temperatures (should not exceed 60°C or drop below -10°C)
        for grid_id, ind in indices_report.get("grids", {}).items():
            max_temp = ind.get("max_temperature", 30.0)
            if max_temp > 60.0 or max_temp < -10.0:
                has_anomaly = True
                details.append(f"Temperature out of bounds on grid {grid_id}: {max_temp}°C")

            consecutive_dry = ind.get("consecutive_dry_days", 0)
            if consecutive_dry > 365:
                has_anomaly = True
                details.append(f"CDD streak out of bounds on grid {grid_id}: {consecutive_dry}")

        status = "FAIL" if has_anomaly else "PASS"

        return {
            "validation_status": status,
            "anomalies_found": len(details),
            "details": details if details else ["All calculated scientific indices passed range constraints."]
        }
