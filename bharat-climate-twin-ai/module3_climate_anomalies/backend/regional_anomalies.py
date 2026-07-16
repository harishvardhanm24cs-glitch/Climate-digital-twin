from collections import defaultdict
from typing import Dict, Any, List
from climate_twin_core.state_engine.grid_repository import GridRepository
from module3_climate_anomalies.backend.severity_classifier import ClimateSeverityClassifier

class RegionalAnomalyCalculator:
    """
    Regional Anomaly Calculator (Module 3 – Phase 3.4).
    Aggregates cell-level anomalies into district severity layers.
    """

    def __init__(self, grid_repo: GridRepository):
        self.grid_repo = grid_repo

    def compute(self, grid_anomalies: Dict[str, Any]) -> Dict[str, Any]:
        """
        Group grid anomalies by administrative district.
        """
        by_district = defaultdict(list)
        for grid_id, anom in grid_anomalies.items():
            cell = self.grid_repo.get_by_id(grid_id)
            district_name = cell.district if cell else "Tamil Nadu"
            by_district[district_name].append(anom)

        district_stats = {}
        for dist_name, anoms in by_district.items():
            rain_anoms = [x["rainfall"]["daily_rainfall_anomaly"] for x in anoms]
            temp_anoms = [x["temperature"]["mean_temperature_anomaly"] for x in anoms]
            rain_z_scores = [x["rainfall"]["rainfall_z_score"] for x in anoms]
            temp_z_scores = [x["temperature"]["temperature_z_score"] for x in anoms]

            avg_rain_anom = sum(rain_anoms) / len(rain_anoms) if rain_anoms else 0.0
            avg_temp_anom = sum(temp_anoms) / len(temp_anoms) if temp_anoms else 0.0
            avg_rain_z = sum(rain_z_scores) / len(rain_z_scores) if rain_z_scores else 0.0
            avg_temp_z = sum(temp_z_scores) / len(temp_z_scores) if temp_z_scores else 0.0

            # Combined severity index (max of z-scores)
            max_z = max(abs(avg_rain_z), abs(avg_temp_z))
            # Determine district level classification
            severity_class = ClimateSeverityClassifier.classify(avg_temp_z) # use temp z-score as severity baseline

            district_stats[dist_name] = {
                "cell_count": len(anoms),
                "district_rain_anomaly": round(avg_rain_anom, 2),
                "district_temp_anomaly": round(avg_temp_anom, 2),
                "combined_anomaly_score": round(max_z, 3),
                "severity_classification": severity_class
            }

        # Rankings
        rankings = sorted(
            [{"district": k, "score": v["combined_anomaly_score"], "severity": v["severity_classification"]} for k, v in district_stats.items()],
            key=lambda x: x["score"],
            reverse=True
        )

        return {
            "districts": district_stats,
            "regional_rankings": rankings,
            "regional_severity_summary": rankings[0]["severity"] if rankings else "Normal"
        }
