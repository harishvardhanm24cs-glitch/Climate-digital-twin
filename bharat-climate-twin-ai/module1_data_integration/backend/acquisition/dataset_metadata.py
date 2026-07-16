import datetime
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class DatasetMetadata:
    dataset_id: str
    name: str
    source: str
    file_type: str
    coverage: str
    resolution: str
    file_size_mb: float
    status: str
    checksum: str
    variables: List[str] = field(default_factory=list)
    dimensions: Dict[str, int] = field(default_factory=dict)
    coordinates: List[str] = field(default_factory=list)
    crs: str = "EPSG:4326"
    acquired_at: str = field(default_factory=lambda: datetime.datetime.utcnow().isoformat() + "Z")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "dataset_id": self.dataset_id,
            "name": self.name,
            "source": self.source,
            "file_type": self.file_type,
            "coverage": self.coverage,
            "resolution": self.resolution,
            "file_size_mb": self.file_size_mb,
            "status": self.status,
            "checksum": self.checksum,
            "variables": self.variables,
            "dimensions": self.dimensions,
            "coordinates": self.coordinates,
            "crs": self.crs,
            "acquired_at": self.acquired_at
        }
