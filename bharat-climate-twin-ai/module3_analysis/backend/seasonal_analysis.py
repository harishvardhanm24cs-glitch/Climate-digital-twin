from collections import defaultdict
from typing import List, Dict, Any
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from module3_analysis.backend.analysis_config import SEASONS
from module3_analysis.backend.analysis_statistics import ClimateStatisticsCalculator


class SeasonalAnalyzer:
    """
    Seasonal Analyzer (Module 3 – Phase 3.1).
    Segments historical climate observations into meteorological seasons 
    and computes aggregate climate variables.
    """

    @staticmethod
    def get_season_name(month: int) -> str:
        for name, months in SEASONS.items():
            if month in months:
                return name
        return "Unknown"

    def analyze_seasons(self, history: List[StateSnapshot]) -> Dict[str, Any]:
        """
        Groups historical state snapshots by season and calculates statistics.
        """
        by_season = defaultdict(list)
        for snap in history:
            month = snap.timestamp.month
            season = self.get_season_name(month)
            by_season[season].append(snap)

        report = {}
        for season_name, snaps in by_season.items():
            temps = [s.max_temperature for s in snaps]
            rains = [s.rainfall for s in snaps]
            risks = [s.risk_score for s in snaps]

            report[season_name] = {
                "record_count": len(snaps),
                "temperature": ClimateStatisticsCalculator.compute_summary(temps),
                "rainfall": ClimateStatisticsCalculator.compute_summary(rains),
                "risk": ClimateStatisticsCalculator.compute_summary(risks)
            }

        return report
