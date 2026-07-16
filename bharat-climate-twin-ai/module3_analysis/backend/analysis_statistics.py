import math
from typing import List, Dict, Any

class ClimateStatisticsCalculator:
    """
    Climate Statistics Calculator (Module 3 – Phase 3.1).
    Performs scientific statistical computations on climate data lists.
    """

    @staticmethod
    def calculate_mean(values: List[float]) -> float:
        if not values:
            return 0.0
        return round(sum(values) / len(values), 4)

    @staticmethod
    def calculate_median(values: List[float]) -> float:
        if not values:
            return 0.0
        sorted_vals = sorted(values)
        n = len(sorted_vals)
        mid = n // 2
        if n % 2 == 0:
            return round((sorted_vals[mid - 1] + sorted_vals[mid]) / 2.0, 4)
        return round(sorted_vals[mid], 4)

    @staticmethod
    def calculate_max(values: List[float]) -> float:
        if not values:
            return 0.0
        return round(max(values), 4)

    @staticmethod
    def calculate_min(values: List[float]) -> float:
        if not values:
            return 0.0
        return round(min(values), 4)

    @staticmethod
    def calculate_variance(values: List[float]) -> float:
        if len(values) < 2:
            return 0.0
        mean = sum(values) / len(values)
        sq_diff_sum = sum((x - mean) ** 2 for x in values)
        # Sample variance (n-1)
        return round(sq_diff_sum / (len(values) - 1), 4)

    @staticmethod
    def calculate_std_dev(values: List[float]) -> float:
        var = ClimateStatisticsCalculator.calculate_variance(values)
        return round(math.sqrt(var), 4)

    @classmethod
    def compute_summary(cls, values: List[float]) -> Dict[str, float]:
        """Generate a complete statistical summary dictionary for a list of values."""
        if not values:
            return {
                "mean": 0.0, "median": 0.0, "max": 0.0, "min": 0.0, "variance": 0.0, "std_dev": 0.0
            }
        return {
            "mean": cls.calculate_mean(values),
            "median": cls.calculate_median(values),
            "max": cls.calculate_max(values),
            "min": cls.calculate_min(values),
            "variance": cls.calculate_variance(values),
            "std_dev": cls.calculate_std_dev(values)
        }
