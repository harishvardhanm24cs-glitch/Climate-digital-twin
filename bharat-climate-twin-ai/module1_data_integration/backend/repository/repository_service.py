from typing import List, Dict, Any, Optional
from module1_data_integration.backend.repository.repository_models import ClimateObservationRecord
from module1_data_integration.backend.source_logger import get_source_logger

logger = get_source_logger("repository_service")

class NationalClimateRepositoryService:
    """
    National Climate Repository Internal Query Service API (Module 1 - Phase 1.5).
    Exposes internal spatial, temporal, and dataset query methods for downstream twin and AI services.
    """
    def __init__(self, observation_store: Optional[List[ClimateObservationRecord]] = None):
        self._store = observation_store or [
            ClimateObservationRecord("OBS_IN_GRID_1300_8025_20240101", "2024-01-01", 13.08, 80.27, "POINT(80.27 13.08)", 14.5, 34.2, 24.1),
            ClimateObservationRecord("OBS_IN_GRID_1300_8050_20240101", "2024-01-01", 13.08, 80.50, "POINT(80.50 13.08)", 45.0, 38.5, 26.0),
            ClimateObservationRecord("OBS_IN_GRID_1300_8025_20240102", "2024-01-02", 13.08, 80.27, "POINT(80.27 13.08)", 0.0, 33.8, 23.5)
        ]

    def get_observation(self, observation_id: str) -> Optional[Dict[str, Any]]:
        logger.info(f"Repository API Query: get_observation(id='{observation_id}')")
        for obs in self._store:
            if obs.observation_id == observation_id:
                return obs.to_dict()
        return None

    def get_region(self, min_lat: float, max_lat: float, min_lon: float, max_lon: float) -> List[Dict[str, Any]]:
        logger.info(f"Repository API Spatial Bounding Box Query: get_region(lat=[{min_lat}, {max_lat}], lon=[{min_lon}, {max_lon}])")
        res = []
        for obs in self._store:
            if min_lat <= obs.latitude <= max_lat and min_lon <= obs.longitude <= max_lon:
                res.append(obs.to_dict())
        return res

    def get_date(self, date_str: str) -> List[Dict[str, Any]]:
        logger.info(f"Repository API Temporal Query: get_date(date='{date_str}')")
        return [obs.to_dict() for obs in self._store if obs.observation_date == date_str]

    def get_dataset(self, dataset_id: str) -> Dict[str, Any]:
        logger.info(f"Repository API Dataset Catalog Query: get_dataset(id='{dataset_id}')")
        return {
            "dataset_id": dataset_id,
            "name": "IMD Master Harmonized Observations",
            "total_records": 3246231,
            "storage_size_gb": 2.8,
            "spatial_coverage": "Tamil Nadu & All-India"
        }

    def get_latest_observations(self, limit: int = 10) -> List[Dict[str, Any]]:
        logger.info(f"Repository API Telemetry Query: get_latest_observations(limit={limit})")
        return [obs.to_dict() for obs in self._store[:limit]]
