from collections import defaultdict
from typing import Dict, Any, List
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.grid_repository import GridRepository

class RegionalIndicesCalculator:
    """
    Regional Indices Calculator (Module 3 – Phase 3.3).
    Aggregates climate index profiles across administrative boundaries and districts.
    """

    def __init__(self, grid_repo: GridRepository):
        self.grid_repo = grid_repo

    def compute(self, states: List[StateSnapshot]) -> Dict[str, Any]:
        """
        Group indices by district and generate ranking comparison reports.
        """
        by_district = defaultdict(list)
        for snap in states:
            cell = self.grid_repo.get_by_id(snap.grid_id)
            district_name = cell.district if cell else "Tamil Nadu"
            by_district[district_name].append(snap)

        district_stats = {}
        for dist_name, snaps in by_district.items():
            temps = [s.max_temperature for s in snaps]
            rains = [s.rainfall for s in snaps]
            risks = [s.risk_score for s in snaps]

            avg_temp = sum(temps) / len(temps) if temps else 0.0
            avg_rain = sum(rains) / len(rains) if rains else 0.0
            avg_risk = sum(risks) / len(risks) if risks else 1.0

            district_stats[dist_name] = {
                "cell_count": len(snaps),
                "district_mean_temperature": round(avg_temp, 2),
                "district_mean_rainfall": round(avg_rain, 2),
                "district_mean_risk": round(avg_risk, 2)
            }

        # Rankings
        temp_ranking = sorted(
            [{"district": k, "mean_temp": v["district_mean_temperature"]} for k, v in district_stats.items()],
            key=lambda x: x["mean_temp"],
            reverse=True
        )
        
        rain_ranking = sorted(
            [{"district": k, "mean_rain": v["district_mean_rainfall"]} for k, v in district_stats.items()],
            key=lambda x: x["mean_rain"],
            reverse=True
        )

        return {
            "districts": district_stats,
            "rankings": {
                "temperature_ranking": temp_ranking,
                "rainfall_ranking": rain_ranking
            }
        }
