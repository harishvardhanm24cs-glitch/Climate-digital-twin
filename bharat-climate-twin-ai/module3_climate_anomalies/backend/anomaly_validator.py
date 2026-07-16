from typing import Dict, Any

class ClimateAnomalyValidator:
    """
    Anomaly Validator (Module 3 – Phase 3.4).
    Ensures compiled deviations and z-scores fall within physically acceptable limits.
    """

    @staticmethod
    def validate(anomalies_report: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate boundaries and compile a validation status.
        """
        has_anomaly = False
        details = []

        for grid_id, anom in anomalies_report.get("grids", {}).items():
            z_score = anom.get("temperature", {}).get("temperature_z_score", 0.0)
            if abs(z_score) > 10.0:
                has_anomaly = True
                details.append(f"Outlier temp Z-score on grid {grid_id}: {z_score}")

            pct_diff = anom.get("rainfall", {}).get("percentage_difference", 0.0)
            if abs(pct_diff) > 10000.0:
                has_anomaly = True
                details.append(f"Extreme rain pct difference on grid {grid_id}: {pct_diff}%")

        status = "FAIL" if has_anomaly else "PASS"

        return {
            "validation_status": status,
            "anomalies_found": len(details),
            "details": details if details else ["All calculated anomaly products passed boundary check constraints."]
        }
