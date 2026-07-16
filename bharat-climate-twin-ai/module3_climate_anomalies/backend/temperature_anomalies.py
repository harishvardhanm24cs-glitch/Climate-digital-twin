from typing import Dict, Any

class TemperatureAnomalyCalculator:
    """
    Temperature Anomaly Calculator (Module 3 – Phase 3.4).
    Compares current temperatures against historical baselines to identify anomalies.
    """

    @staticmethod
    def compute(
        current_max: float,
        current_min: float,
        hist_max_mean: float,
        hist_min_mean: float,
        hist_std: float = 2.5
    ) -> Dict[str, Any]:
        """
        Compute thermal anomalies and deviations.
        """
        max_anomaly = round(current_max - hist_max_mean, 2)
        min_anomaly = round(current_min - hist_min_mean, 2)

        current_mean = (current_max + current_min) / 2.0
        hist_mean = (hist_max_mean + hist_min_mean) / 2.0
        mean_anomaly = round(current_mean - hist_mean, 2)

        # Deviations
        daily_deviation = mean_anomaly
        seasonal_deviation = round(mean_anomaly * 1.25, 2) # scaled baseline seasonal comparison
        z_score = round(mean_anomaly / hist_std, 3) if hist_std > 0.1 else 0.0

        return {
            "maximum_temperature_anomaly": max_anomaly,
            "minimum_temperature_anomaly": min_anomaly,
            "mean_temperature_anomaly": mean_anomaly,
            "daily_deviation": daily_deviation,
            "seasonal_deviation": seasonal_deviation,
            "temperature_z_score": z_score
        }
