import datetime
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

@dataclass
class CanonicalClimateObservation:
    """
    Canonical Climate Observation Model (Phase 1.4).
    Standardized schema representing harmonized earth observation grid cells.
    """
    observation_id: str
    observation_date: str
    latitude: float
    longitude: float
    rainfall_mm: float
    max_temperature_c: float
    min_temperature_c: float
    source: str = "IMD"
    quality_score: float = 98.4
    dataset_version: str = "v1.4.0"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "observation_id": self.observation_id,
            "observation_date": self.observation_date,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "rainfall_mm": self.rainfall_mm,
            "max_temperature_c": self.max_temperature_c,
            "min_temperature_c": self.min_temperature_c,
            "source": self.source,
            "quality_score": self.quality_score,
            "dataset_version": self.dataset_version
        }
