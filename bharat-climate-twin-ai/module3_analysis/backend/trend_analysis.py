from typing import List, Dict, Tuple, Any

class TrendAnalyzer:
    """
    Trend Analyzer (Module 3 – Phase 3.1).
    Computes regression slopes and trend vectors for climate observations.
    """

    @staticmethod
    def calculate_linear_regression(x: List[float], y: List[float]) -> Tuple[float, float]:
        """
        Calculate linear regression slope and intercept.
        y = mx + c
        Returns (m, c)
        """
        n = len(x)
        if n < 2 or len(y) != n:
            return 0.0, 0.0

        sum_x = sum(x)
        sum_y = sum(y)
        sum_xx = sum(val ** 2 for val in x)
        sum_xy = sum(x[i] * y[i] for i in range(n))

        denominator = (n * sum_xx) - (sum_x ** 2)
        if abs(denominator) < 1e-8:
            return 0.0, 0.0

        slope = ((n * sum_xy) - (sum_x * sum_y)) / denominator
        intercept = (sum_y - (slope * sum_x)) / n
        return round(slope, 4), round(intercept, 4)

    @classmethod
    def analyze_sequence_trend(cls, values: List[float]) -> Dict[str, Any]:
        """
        Analyze trend over a sequence of numeric values.
        Treats indices (0, 1, 2...) as x values.
        """
        if not values:
            return {"slope": 0.0, "intercept": 0.0, "direction": "STABLE", "details": "No data"}
        if len(values) < 2:
            return {"slope": 0.0, "intercept": values[0], "direction": "STABLE", "details": "Insufficient data"}

        x = list(range(len(values)))
        slope, intercept = cls.calculate_linear_regression(x, values)

        if slope > 0.02:
            direction = "INCREASING"
        elif slope < -0.02:
            direction = "DECREASING"
        else:
            direction = "STABLE"

        return {
            "slope": slope,
            "intercept": intercept,
            "direction": direction,
            "start_val": round(values[0], 2),
            "end_val": round(values[-1], 2),
            "delta": round(values[-1] - values[0], 2)
        }
