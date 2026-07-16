from typing import List, Dict, Any, Tuple
from climate_twin_core.state_engine.grid_repository import GridCell, GridRepository


class SpatialIndex:
    """
    Spatial Index Engine (Module 2 - Phase 2.2).
    Provides efficient bounding box searches, nearest grid lookups,
    and district-level spatial aggregations over the Tamil Nadu grid mesh.
    """

    def __init__(self, repository: GridRepository):
        self._repo = repository

    def bbox_query(
        self,
        min_lat: float, max_lat: float,
        min_lon: float, max_lon: float
    ) -> List[GridCell]:
        """Return all grid cells inside the given bounding box."""
        return self._repo.get_by_region(min_lat, max_lat, min_lon, max_lon)

    def nearest(self, lat: float, lon: float) -> GridCell:
        """Return the closest grid cell centre to the given coordinate."""
        cells = self._repo.get_all()
        if not cells:
            raise ValueError("Grid repository is empty.")
        return min(
            cells,
            key=lambda c: (c.latitude - lat) ** 2 + (c.longitude - lon) ** 2
        )

    def coverage_summary(self) -> Dict[str, Any]:
        """Return spatial coverage statistics for all registered grid cells."""
        bbox = self._repo.get_bounding_box()
        cells = self._repo.get_all()
        if not cells:
            return {"total_cells": 0, "coverage_area_deg2": 0, "bounding_box": None}

        lat_span = (bbox["max_lat"] - bbox["min_lat"]) if bbox else 0
        lon_span = (bbox["max_lon"] - bbox["min_lon"]) if bbox else 0

        return {
            "total_cells": self._repo.count(),
            "coverage_area_deg2": round(lat_span * lon_span, 4),
            "lat_span_deg": round(lat_span, 4),
            "lon_span_deg": round(lon_span, 4),
            "resolution_deg": 0.25,
            "crs": "EPSG:4326 WGS84",
            "bounding_box": bbox
        }

    def build_grid_index(self) -> Dict[Tuple[float, float], str]:
        """Build a (lat, lon) → grid_id lookup table for O(1) coordinate resolution."""
        return {
            (round(c.latitude, 4), round(c.longitude, 4)): c.grid_id
            for c in self._repo.get_all()
        }
