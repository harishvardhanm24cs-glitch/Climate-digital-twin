from typing import Dict, Any, List

class RainfallAnomalyCalculator:
    """
    Rainfall Anomaly Calculator (Module 3 – Phase 3.4).
    Compares current rainfall against historical baselines to identify anomalies.
    """

    @staticmethod
    def compute(
        current_rain: float,
        hist_mean: float,
        hist_std: float
    ) -> Dict[str, Any]:
        """
        Compute precipitation deviations, percentage differences, and z-scores.
        """
        daily_anomaly = round(current_rain - hist_mean, 2)
        pct_diff = round((daily_anomaly / hist_mean) * 100.0, 2) if hist_mean != 0.0 else 0.0
        
        # Z-score (standardized deviation)
        z_score = round(daily_anomaly / hist_std, 3) if hist_std > 0.1 else 0.0

        # Weekly / Monthly aggregates (simulated or simplified bounds)
        weekly_anomaly = round(daily_anomaly * 7.0, 2)
        monthly_anomaly = round(daily_anomaly * 30.0, 2)
        seasonal_anomaly = round(daily_anomaly * 90.0, 2)

        return {
            "daily_rainfall_anomaly": daily_anomaly,
            "weekly_rainfall_anomaly": weekly_anomaly,
            "monthly_rainfall_anomaly": monthly_anomaly,
            "seasonal_rainfall_anomaly": seasonal_anomaly,
            "percentage_difference": pct_diff,
            "rainfall_z_score": z_score
        }
