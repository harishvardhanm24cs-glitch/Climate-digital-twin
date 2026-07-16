import datetime
from typing import Dict, Any, List, Optional
from climate_twin_core.state_engine.grid_repository import GridCell, GridRepository
from climate_twin_core.state_engine.state_snapshot import StateSnapshot


class GeoJSONGenerator:
    """
    GeoJSON Generator (Module 2 - Phase 2.2).
    Produces Leaflet-ready GeoJSON FeatureCollections by binding spatial GridCells
    with live StateSnapshot meteorological values from the Climate State Engine.
    Supports Point features and rectangular Polygon cell boundaries.
    """

    def __init__(self, repository: GridRepository):
        self._repo = repository

    def _state_map(
        self, states: Optional[List[StateSnapshot]] = None
    ) -> Dict[str, StateSnapshot]:
        if not states:
            return {}
        return {s.grid_id: s for s in states}

    def _cell_color(self, rainfall: float, max_temp: float, status: str) -> str:
        if status == "CRITICAL":
            return "#E74C3C"
        if status == "WARNING":
            return "#E67E22"
        if rainfall >= 50:
            return "#1A6EBF"
        if rainfall >= 10:
            return "#27AE60"
        return "#2ECC71"

    def generate_point_collection(
        self, states: Optional[List[StateSnapshot]] = None
    ) -> Dict[str, Any]:
        """
        Generate a GeoJSON FeatureCollection of Point features for every grid cell.
        If states are provided, enriches each feature with live climate values.
        """
        s_map = self._state_map(states)
        features = []

        for cell in self._repo.get_all():
            snap = s_map.get(cell.grid_id)
            rainfall = snap.rainfall if snap else 0.0
            max_t = snap.max_temperature if snap else 0.0
            min_t = snap.min_temperature if snap else 0.0
            risk = snap.risk_score if snap else 0.0
            status = snap.status if snap else "CURRENT"
            version = snap.version if snap else 1

            features.append({
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [cell.longitude, cell.latitude]
                },
                "properties": {
                    "grid_id": cell.grid_id,
                    "latitude": cell.latitude,
                    "longitude": cell.longitude,
                    "district": cell.district,
                    "rainfall_mm": rainfall,
                    "max_temperature_c": max_t,
                    "min_temperature_c": min_t,
                    "risk_score": risk,
                    "status": status,
                    "version": version,
                    "geometry_wkt": cell.geometry_wkt,
                    "fill_color": self._cell_color(rainfall, max_t, status)
                }
            })

        return {
            "type": "FeatureCollection",
            "generated_at": datetime.datetime.utcnow().isoformat() + "Z",
            "crs": "EPSG:4326",
            "total_features": len(features),
            "features": features
        }

    def generate_polygon_collection(
        self, states: Optional[List[StateSnapshot]] = None, half_deg: float = 0.125
    ) -> Dict[str, Any]:
        """
        Generate a GeoJSON FeatureCollection of rectangular Polygon grid boundary cells.
        Each polygon bounds one 0.25° x 0.25° climate grid cell.
        """
        s_map = self._state_map(states)
        features = []

        for cell in self._repo.get_all():
            lat, lon = cell.latitude, cell.longitude
            # Build rectangular cell boundary
            coords = [[
                [lon - half_deg, lat - half_deg],
                [lon + half_deg, lat - half_deg],
                [lon + half_deg, lat + half_deg],
                [lon - half_deg, lat + half_deg],
                [lon - half_deg, lat - half_deg],
            ]]

            snap = s_map.get(cell.grid_id)
            rainfall = snap.rainfall if snap else 0.0
            max_t = snap.max_temperature if snap else 0.0
            min_t = snap.min_temperature if snap else 0.0
            status = snap.status if snap else "CURRENT"

            features.append({
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": coords},
                "properties": {
                    "grid_id": cell.grid_id,
                    "latitude": lat,
                    "longitude": lon,
                    "rainfall_mm": rainfall,
                    "max_temperature_c": max_t,
                    "min_temperature_c": min_t,
                    "status": status,
                    "fill_color": self._cell_color(rainfall, max_t, status),
                    "fill_opacity": 0.55
                }
            })

        return {
            "type": "FeatureCollection",
            "generated_at": datetime.datetime.utcnow().isoformat() + "Z",
            "crs": "EPSG:4326",
            "total_features": len(features),
            "features": features
        }
