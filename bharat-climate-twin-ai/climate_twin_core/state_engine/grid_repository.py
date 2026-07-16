import datetime
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

@dataclass
class GridCell:
    """
    Represents a single climate grid cell in the Digital Twin spatial mesh.
    Uses WGS84 EPSG:4326 coordinates at 0.25° resolution.
    """
    grid_id: str
    latitude: float
    longitude: float
    geometry_wkt: str
    district: str = "Tamil Nadu"
    state: str = "Tamil Nadu"
    resolution_deg: float = 0.25
    created_at: str = field(default_factory=lambda: datetime.datetime.utcnow().isoformat() + "Z")

    def to_dict(self):
        return {
            "grid_id": self.grid_id,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "geometry_wkt": self.geometry_wkt,
            "district": self.district,
            "state": self.state,
            "resolution_deg": self.resolution_deg
        }


class GridRepository:
    """
    Grid Cell Spatial Repository (Module 2 - Phase 2.2).
    In-memory registry of all Tamil Nadu climate grid cells with coordinate lookup and filtering.
    """
    def __init__(self):
        self._cells: Dict[str, GridCell] = {}

    def register(self, cell: GridCell) -> None:
        self._cells[cell.grid_id] = cell

    def get_all(self) -> List[GridCell]:
        return list(self._cells.values())

    def get_by_id(self, grid_id: str) -> Optional[GridCell]:
        return self._cells.get(grid_id)

    def get_by_region(
        self,
        min_lat: float, max_lat: float,
        min_lon: float, max_lon: float
    ) -> List[GridCell]:
        return [
            c for c in self._cells.values()
            if min_lat <= c.latitude <= max_lat and min_lon <= c.longitude <= max_lon
        ]

    def count(self) -> int:
        return len(self._cells)

    def get_bounding_box(self) -> Optional[Dict]:
        if not self._cells:
            return None
        lats = [c.latitude for c in self._cells.values()]
        lons = [c.longitude for c in self._cells.values()]
        return {
            "min_lat": round(min(lats), 4),
            "max_lat": round(max(lats), 4),
            "min_lon": round(min(lons), 4),
            "max_lon": round(max(lons), 4),
            "leaflet_bounds": [
                [round(min(lats), 4), round(min(lons), 4)],
                [round(max(lats), 4), round(max(lons), 4)]
            ]
        }
