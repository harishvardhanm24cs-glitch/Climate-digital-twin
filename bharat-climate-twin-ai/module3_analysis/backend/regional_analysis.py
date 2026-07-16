from collections import defaultdict
from typing import List, Dict, Any
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.grid_repository import GridRepository
from module3_analysis.backend.analysis_statistics import ClimateStatisticsCalculator


class RegionalAnalyzer:
    """
    Regional Analyzer (Module 3 – Phase 3.1).
    Groups climate states by administrative districts and regions,
    and calculates regional diagnostic statistics.
    """

    def __init__(self, grid_repo: GridRepository):
        self.grid_repo = grid_repo

    def analyze_districts(self, states: List[StateSnapshot]) -> Dict[str, Any]:
        """
        Group active grid cell snapshots by district and compute descriptive aggregates.
        """
        by_district = defaultdict(list)
        
        for snap in states:
            cell = self.grid_repo.get_by_id(snap.grid_id)
            district_name = cell.district if cell else "Tamil Nadu"
            by_district[district_name].append(snap)

        report = {}
        for dist_name, snaps in by_district.items():
            temps = [s.max_temperature for s in snaps]
            rains = [s.rainfall for s in snaps]
            risks = [s.risk_score for s in snaps]

            report[dist_name] = {
                "cell_count": len(snaps),
                "temperature": ClimateStatisticsCalculator.compute_summary(temps),
                "rainfall": ClimateStatisticsCalculator.compute_summary(rains),
                "risk": ClimateStatisticsCalculator.compute_summary(risks)
            }

        return report

    def rank_districts(self, district_stats: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Generate rankings of districts by highest average temperature and highest rainfall.
        """
        temp_ranking = []
        rain_ranking = []

        for dist_name, stats in district_stats.items():
            temp_ranking.append({
                "district": dist_name,
                "avg_temp": stats["temperature"]["mean"],
                "max_temp": stats["temperature"]["max"]
            })
            rain_ranking.append({
                "district": dist_name,
                "avg_rain": stats["rainfall"]["mean"],
                "total_rain": stats["rainfall"]["max"]  # simplified
            })

        temp_ranking.sort(key=lambda x: x["avg_temp"], reverse=True)
        rain_ranking.sort(key=lambda x: x["avg_rain"], reverse=True)

        return {
            "temperature_ranking": temp_ranking,
            "rainfall_ranking": rain_ranking
        }
