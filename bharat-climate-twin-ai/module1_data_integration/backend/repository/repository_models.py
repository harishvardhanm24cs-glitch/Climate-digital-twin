import datetime
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

@dataclass
class ClimateObservationRecord:
    observation_id: str
    observation_date: str
    latitude: float
    longitude: float
    geometry_wkt: str
    rainfall_mm: float
    max_temperature_c: float
    min_temperature_c: float
    source: str = "IMD"
    quality_score: float = 98.4

    def to_dict(self) -> Dict[str, Any]:
        return {
            "observation_id": self.observation_id,
            "observation_date": self.observation_date,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "geometry_wkt": self.geometry_wkt,
            "rainfall_mm": self.rainfall_mm,
            "max_temperature_c": self.max_temperature_c,
            "min_temperature_c": self.min_temperature_c,
            "source": self.source,
            "quality_score": self.quality_score
        }

@dataclass
class DatasetVersionRecord:
    version_id: str
    version_name: str
    record_count: int
    created_at: str = field(default_factory=lambda: datetime.datetime.utcnow().isoformat() + "Z")

@dataclass
class ImportHistoryRecord:
    import_id: str
    dataset_name: str
    records_imported: int
    status: str
    timestamp: str = field(default_factory=lambda: datetime.datetime.utcnow().isoformat() + "Z")
