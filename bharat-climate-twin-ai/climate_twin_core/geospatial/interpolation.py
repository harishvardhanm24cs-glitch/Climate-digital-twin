import math
import numpy as np
from typing import List, Dict, Any, Tuple, Optional

class SpatialInterpolationEngine:
    """
    Spatial Interpolation Engine for Geospatial Mesh Grid Generation.
    Uses Inverse Distance Weighting (IDW) and spatial weighting algorithms to interpolate
    sparse ground point observations (AWS stations) onto uniform coordinate meshes across India.
    """
    def __init__(self, power: float = 2.0):
        self.power = power

    @staticmethod
    def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculates Euclidean distance in coordinate degrees."""
        return math.sqrt((lat1 - lat2) ** 2 + (lon1 - lon2) ** 2)

    def idw_interpolate_point(
        self,
        target_lat: float,
        target_lon: float,
        station_points: List[Dict[str, Any]],
        value_key: str = "val",
        min_distance_epsilon: float = 1e-4
    ) -> float:
        """
        Interpolates a single spatial value at (target_lat, target_lon) from surrounding stations.
        """
        if not station_points:
            return 0.0

        weights = []
        values = []

        for station in station_points:
            s_lat = float(station["latitude"])
            s_lon = float(station["longitude"])
            val = float(station.get(value_key, 0.0))

            dist = self.calculate_distance(target_lat, target_lon, s_lat, s_lon)
            if dist < min_distance_epsilon:
                return val  # Direct hit on station location

            weight = 1.0 / (dist ** self.power)
            weights.append(weight)
            values.append(val)

        total_weight = sum(weights)
        if total_weight == 0.0:
            return float(np.mean(values))

        interpolated_value = sum(w * v for w, v in zip(weights, values)) / total_weight
        return round(float(interpolated_value), 2)

    def interpolate_mesh_grid(
        self,
        target_coords: List[Tuple[float, float]],
        station_points: List[Dict[str, Any]],
        value_keys: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Interpolates full grid mesh for multiple variables across coordinate points.
        """
        mesh_results = []
        for lat, lon in target_coords:
            grid_entry = {"latitude": lat, "longitude": lon}
            for key in value_keys:
                grid_entry[key] = self.idw_interpolate_point(lat, lon, station_points, value_key=key)
            mesh_results.append(grid_entry)
        return mesh_results
