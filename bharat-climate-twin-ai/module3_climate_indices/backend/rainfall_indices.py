from typing import Dict, Any, List

class RainfallIndicesCalculator:
    """
    Rainfall Indices Calculator (Module 3 – Phase 3.3).
    Computes precipitation indicators from current and historical data series.
    """

    @staticmethod
    def calculate_streaks(daily_rainfalls: List[float], threshold: float = 1.0) -> Dict[str, int]:
        """
        Calculate consecutive wet days (CWD) and consecutive dry days (CDD) streaks.
        CWD: Max sequence of days with rainfall > threshold.
        CDD: Max sequence of days with rainfall <= threshold.
        """
        max_cwd = 0
        max_cdd = 0
        
        current_cwd = 0
        current_cdd = 0

        for r in daily_rainfalls:
            if r > threshold:
                current_cwd += 1
                current_cdd = 0
                if current_cwd > max_cwd:
                    max_cwd = current_cwd
            else:
                current_cdd += 1
                current_cwd = 0
                if current_cdd > max_cdd:
                    max_cdd = current_cdd

        return {"consecutive_wet_days": max_cwd, "consecutive_dry_days": max_cdd}

    @classmethod
    def compute(cls, daily_rainfalls: List[float]) -> Dict[str, Any]:
        """
        Compute comprehensive precipitation indicators.
        """
        if not daily_rainfalls:
            return {
                "daily_rainfall": 0.0,
                "cumulative_rainfall": 0.0,
                "rainfall_7_day": 0.0,
                "rainfall_30_day": 0.0,
                "rainfall_intensity": 0.0,
                "consecutive_wet_days": 0,
                "consecutive_dry_days": 0
            }

        daily_val = daily_rainfalls[-1]
        cumulative = sum(daily_rainfalls)
        
        r7 = daily_rainfalls[-7:] if len(daily_rainfalls) >= 7 else daily_rainfalls
        r30 = daily_rainfalls[-30:] if len(daily_rainfalls) >= 30 else daily_rainfalls
        
        r7_sum = sum(r7)
        r30_sum = sum(r30)

        # Rainfall Intensity: average of rain on wet days
        wet_days = [r for r in daily_rainfalls if r > 1.0]
        intensity = sum(wet_days) / len(wet_days) if wet_days else 0.0

        streaks = cls.calculate_streaks(daily_rainfalls)

        return {
            "daily_rainfall": round(daily_val, 2),
            "cumulative_rainfall": round(cumulative, 2),
            "rainfall_7_day": round(r7_sum / len(r7), 2),
            "rainfall_30_day": round(r30_sum / len(r30), 2),
            "rainfall_intensity": round(intensity, 2),
            "consecutive_wet_days": streaks["consecutive_wet_days"],
            "consecutive_dry_days": streaks["consecutive_dry_days"]
        }
