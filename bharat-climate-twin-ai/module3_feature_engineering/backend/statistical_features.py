import math
from typing import Dict, Any, List

class StatisticalFeatureGenerator:
    """
    Statistical Feature Generator (Module 3 – Phase 3.2).
    Generates z-scores and variance deviations from reference baselines.
    """

    @staticmethod
    def generate(
        rain: float,
        max_temp: float,
        baseline_temp: float = 32.0,
        baseline_rain: float = 10.0
    ) -> Dict[str, Any]:
        """
        Generate z-scores and deviations from regional historical baselines.
        """
        rainfall_anomaly = round(rain - baseline_rain, 2)
        temp_anomaly = round(max_temp - baseline_temp, 2)
        percent_diff = round((temp_anomaly / baseline_temp) * 100.0, 2) if baseline_temp != 0.0 else 0.0
        z_score = round(temp_anomaly / 2.5, 3)

        anomaly_severity = "CRITICAL" if abs(z_score) > 2.5 else "NORMAL"

        return {
            "rainfall_anomaly": rainfall_anomaly,
            "temperature_anomaly": temp_anomaly,
            "rolling_climate_baseline": baseline_temp,
            "historical_difference": temp_anomaly,
            "percent_difference": percent_diff,
            "z_score": z_score,
            "anomaly_severity": anomaly_severity
        }
