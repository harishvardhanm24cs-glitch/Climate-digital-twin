import math
from typing import Dict, Any, List
from module3_climate_indices.backend.indices_config import HEAT_STRESS_THRESHOLD

class TemperatureIndicesCalculator:
    """
    Temperature Indices Calculator (Module 3 – Phase 3.3).
    Computes thermal indicators from max/min temperature sequences.
    """

    @staticmethod
    def calculate_stability(temps: List[float]) -> float:
        """
        Stability is calculated as the inverse of standard deviation.
        If std dev is extremely small or zero, return a perfect stability coefficient of 10.0.
        """
        n = len(temps)
        if n < 2:
            return 10.0
        mean = sum(temps) / n
        variance = sum((x - mean) ** 2 for x in temps) / (n - 1)
        std_dev = math.sqrt(variance)
        if std_dev < 0.1:
            return 10.0
        return round(1.0 / std_dev, 4)

    @classmethod
    def compute(
        cls,
        max_temps: List[float],
        min_temps: List[float],
        threshold: float = HEAT_STRESS_THRESHOLD
    ) -> Dict[str, Any]:
        """
        Compute thermal indicators.
        """
        if not max_temps or len(min_temps) != len(max_temps):
            return {
                "daily_mean_temperature": 0.0,
                "temperature_range": 0.0,
                "maximum_temperature": 0.0,
                "minimum_temperature": 0.0,
                "heat_stress_indicator": 0,
                "temperature_stability": 10.0
            }

        last_max = max_temps[-1]
        last_min = min_temps[-1]
        mean_val = (last_max + last_min) / 2.0
        temp_range = last_max - last_min

        # Heat stress: count of days exceeding threshold
        heat_days = sum(1 for t in max_temps if t >= threshold)

        # Stability
        stability = cls.calculate_stability(max_temps)

        return {
            "daily_mean_temperature": round(mean_val, 2),
            "temperature_range": round(temp_range, 2),
            "maximum_temperature": round(max(max_temps), 2),
            "minimum_temperature": round(min(min_temps), 2),
            "heat_stress_indicator": heat_days,
            "temperature_stability": stability
        }
