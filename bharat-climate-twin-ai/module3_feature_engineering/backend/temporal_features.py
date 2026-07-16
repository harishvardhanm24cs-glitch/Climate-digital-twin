import datetime
from typing import Dict, Any

class TemporalFeatureGenerator:
    """
    Temporal Feature Generator (Module 3 – Phase 3.2).
    Extracts time-based climate features suitable for AI model inputs.
    """

    @staticmethod
    def get_season(month: int) -> str:
        if month in [12, 1, 2]:
            return "Winter"
        elif month in [3, 4, 5]:
            return "Summer"
        elif month in [6, 7, 8, 9]:
            return "Monsoon"
        else:
            return "Post-Monsoon"

    @staticmethod
    def get_monsoon_phase(month: int) -> str:
        if month in [6, 7, 8, 9]:
            return "Southwest_Monsoon"
        elif month in [10, 11]:
            return "Northeast_Monsoon"
        else:
            return "Non_Monsoon"

    @classmethod
    def generate(cls, timestamp: datetime.datetime) -> Dict[str, Any]:
        """
        Extract calendar and cyclical temporal features from a timestamp.
        """
        year = timestamp.year
        month = timestamp.month
        day = timestamp.day
        week = timestamp.isocalendar()[1]
        day_of_year = timestamp.timetuple().tm_yday
        quarter = (month - 1) // 3 + 1
        
        is_weekend = 1 if timestamp.weekday() in [5, 6] else 0
        is_leap_year = 1 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 0

        return {
            "year": year,
            "quarter": quarter,
            "month": month,
            "week": week,
            "day": day,
            "day_of_year": day_of_year,
            "season": cls.get_season(month),
            "monsoon_phase": cls.get_monsoon_phase(month),
            "is_weekend": is_weekend,
            "is_leap_year": is_leap_year
        }
