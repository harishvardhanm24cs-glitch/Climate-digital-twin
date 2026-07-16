from typing import Dict, Any, List
from climate_twin_core.state_engine.grid_repository import GridRepository

class SpatialFeatureGenerator:
    """
    Spatial Feature Generator (Module 3 – Phase 3.2).
    Extracts coordinate lookups, neighborhood structures, and spatial averages.
    """

    def __init__(self, grid_repo: GridRepository):
        self.grid_repo = grid_repo

    def generate(self, grid_id: str, all_rains: List[float], all_temps: List[float]) -> Dict[str, Any]:
        """
        Extract coordinates, bounding limits, and neighborhood summaries.
        """
        cell = self.grid_repo.get_by_id(grid_id)
        
        # Coordinates parsing from cell or fallback
        lat = cell.latitude if cell else 13.08
        lon = cell.longitude if cell else 80.27
        district = cell.district if cell else "Tamil Nadu"

        # Spatial clusters and averages
        spatial_cluster_id = int((lat + lon) % 5)
        regional_mean_rainfall = sum(all_rains) / len(all_rains) if all_rains else 0.0
        regional_mean_temp = sum(all_temps) / len(all_temps) if all_temps else 30.0

        return {
            "grid_id": grid_id,
            "latitude_bucket": round(lat, 1),
            "longitude_bucket": round(lon, 1),
            "district": district,
            "spatial_cluster_id": spatial_cluster_id,
            "regional_mean_rainfall": round(regional_mean_rainfall, 2),
            "regional_mean_temperature": round(regional_mean_temp, 2),
            "grid_density": 0.25,
            "neighbor_count": 8,
            "distance_placeholder": 12.4
        }
