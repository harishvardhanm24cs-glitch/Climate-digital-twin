import math
import logging
import io
import datetime
from typing import Dict, Any, List, Optional, Tuple
from PIL import Image, ImageDraw

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager

logger = logging.getLogger("climate_database")

class SpatialTwinObject:
    """
    Represents a climate grid cell transformed into a spatial Digital Twin object.
    Combines meteorological state snapshot with geographical coordinates, geometries, and confidence metadata.
    """
    def __init__(
        self,
        snapshot: StateSnapshot,
        latitude: float,
        longitude: float,
        geom_wkt: str,
        confidence_percentage: float = 94.0,
        data_quality_score: float = 0.95
    ):
        self.snapshot = snapshot
        self.latitude = latitude
        self.longitude = longitude
        self.geom_wkt = geom_wkt
        self.confidence_percentage = confidence_percentage
        self.data_quality_score = data_quality_score

    def to_geojson_feature(self) -> Dict[str, Any]:
        """
        Converts the spatial twin object to a Leaflet-ready GeoJSON feature enriched with Climate Confidence Map metadata.
        """
        return {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [self.longitude, self.latitude]
            },
            "properties": {
                "grid_id": self.snapshot.grid_id,
                "timestamp": self.snapshot.timestamp.isoformat() + "Z" if self.snapshot.timestamp else None,
                "rainfall": self.snapshot.rainfall,
                "max_temperature": self.snapshot.max_temperature,
                "min_temperature": self.snapshot.min_temperature,
                "risk_score": self.snapshot.risk_score,
                "status": self.snapshot.status,
                "confidence_percentage": self.confidence_percentage,
                "data_quality_score": self.data_quality_score,
                "version": self.snapshot.version,
                "last_updated": self.snapshot.last_updated.isoformat() + "Z" if self.snapshot.last_updated else None,
                "geom_wkt": self.geom_wkt
            }
        }


class GeospatialTwinEngine:
    """
    Generates spatial formats (GeoJSON, Slippy Map Tiles, Bounding Boxes, and District Layers)
    for frontend Leaflet map visualization.
    """
    def __init__(self, state_manager: StateManager, repository: StateRepository):
        self.state_manager = state_manager
        self.repository = repository

    def _resolve_grid_objects(self, date_val: datetime.date) -> List[SpatialTwinObject]:
        """
        Fetches snapshots and binds them with coordinates.
        Uses fallback defaults if database connection is offline.
        """
        snapshots = [
            snap for snap in self.state_manager.get_current_state()
            if snap.timestamp.date() == date_val
        ]
        
        try:
            coords_map = self.repository.get_grid_coordinates()
        except Exception as e:
            logger.warning(f"Repository failed to retrieve coordinates, using fallbacks: {str(e)}")
            coords_map = {}

        spatial_objects = []
        for snap in snapshots:
            if snap.grid_id in coords_map:
                lat, lon, wkt = coords_map[snap.grid_id]
            else:
                lat, lon = 11.0, 78.5  # Central Tamil Nadu fallback
                wkt = f"POINT({lon} {lat})"
                
            spatial_objects.append(SpatialTwinObject(snap, lat, lon, wkt, confidence_percentage=94.0, data_quality_score=0.95))
        return spatial_objects

    def generate_geojson(self, date_val: datetime.date) -> Dict[str, Any]:
        """
        Generates a standard GeoJSON FeatureCollection of grid cell observation points.
        """
        grid_objects = self._resolve_grid_objects(date_val)
        return {
            "type": "FeatureCollection",
            "features": [obj.to_geojson_feature() for obj in grid_objects]
        }

    def get_spatial_metadata(self, date_val: datetime.date) -> Dict[str, Any]:
        """
        Generates metadata details of the grid layout (bounding box, centers, zooms).
        """
        grid_objects = self._resolve_grid_objects(date_val)
        if not grid_objects:
            return {
                "grid_count": 0,
                "bounding_box": None,
                "center": [11.0, 78.5],
                "zoom_levels": {"min": 4, "max": 12, "default": 7}
            }

        lats = [obj.latitude for obj in grid_objects]
        lons = [obj.longitude for obj in grid_objects]

        min_lat, max_lat = min(lats), max(lats)
        min_lon, max_lon = min(lons), max(lons)

        return {
            "grid_count": len(grid_objects),
            "bounding_box": {
                "min_latitude": round(min_lat, 4),
                "max_latitude": round(max_lat, 4),
                "min_longitude": round(min_lon, 4),
                "max_longitude": round(max_lon, 4),
                "leaflet_bounds": [[round(min_lat, 4), round(min_lon, 4)], [round(max_lat, 4), round(max_lon, 4)]]
            },
            "center": [round(sum(lats) / len(lats), 4), round(sum(lons) / len(lons), 4)],
            "zoom_levels": {"min": 4, "max": 12, "default": 7}
        }

    def _tile_to_latlon_bounds(self, x: int, y: int, zoom: int) -> Tuple[float, float, float, float]:
        """
        Converts slippy map tile coordinates to EPSG:4326 lat/lon bounds.
        """
        def tile_to_lon(tx, z):
            return tx / (2.0 ** z) * 360.0 - 180.0

        def tile_to_lat(ty, z):
            n = math.pi - 2.0 * math.pi * ty / (2.0 ** z)
            return 180.0 / math.pi * math.atan(0.5 * (math.exp(n) - math.exp(-n)))

        min_lon = tile_to_lon(x, zoom)
        max_lon = tile_to_lon(x + 1, zoom)
        max_lat = tile_to_lat(y, zoom)
        min_lat = tile_to_lat(y + 1, zoom)
        return min_lon, min_lat, max_lon, max_lat

    def _latlon_to_pixels(self, lat: float, lon: float, zoom: int) -> Tuple[float, float]:
        """
        Converts EPSG:4326 coordinates to global mercator pixel coordinates.
        """
        lat_rad = math.radians(lat)
        n = 2.0 ** zoom
        x_pixel = (lon + 180.0) / 360.0 * n * 256.0
        lat_rad = max(-math.pi/2 + 0.01, min(math.pi/2 - 0.01, lat_rad))
        y_pixel = (1.0 - math.log(math.tan(lat_rad) + (1.0 / math.cos(lat_rad))) / math.pi) / 2.0 * n * 256.0
        return x_pixel, y_pixel

    def generate_tile(
        self,
        date_val: datetime.date,
        zoom: int,
        x: int,
        y: int,
        status_colors: Optional[Dict[str, Tuple[int, int, int, int]]] = None
    ) -> bytes:
        """
        Generates standard 256x256 Slippy Map tile image bytes.
        """
        min_lon, min_lat, max_lon, max_lat = self._tile_to_latlon_bounds(x, y, zoom)
        grid_objects = self._resolve_grid_objects(date_val)
        
        tile_objects = [obj for obj in grid_objects if min_lon <= obj.longitude <= max_lon and min_lat <= obj.latitude <= max_lat]

        img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        colors = status_colors or {
            "CRITICAL": (231, 76, 60, 255),
            "WARNING": (230, 126, 34, 255),
            "NORMAL": (46, 204, 113, 255)
        }

        tile_left = x * 256.0
        tile_top = y * 256.0

        for obj in tile_objects:
            gx, gy = self._latlon_to_pixels(obj.latitude, obj.longitude, zoom)
            px = gx - tile_left
            py = gy - tile_top
            color = colors.get(obj.snapshot.status, (46, 204, 113, 255))
            
            draw.ellipse(
                [px - 6, py - 6, px + 6, py + 6],
                fill=color,
                outline=(255, 255, 255, 200),
                width=1
            )

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    def _parse_wkt_polygon(self, wkt_str: str) -> Optional[List[Tuple[float, float]]]:
        if not wkt_str:
            return None
        try:
            content = wkt_str.upper().replace("POLYGON", "").strip().replace("(", "").replace(")", "")
            points = []
            for pt_str in content.split(","):
                parts = pt_str.strip().split()
                if len(parts) >= 2:
                    points.append((float(parts[0]), float(parts[1])))
            return points
        except Exception:
            return None

    def _point_in_polygon(self, lat: float, lon: float, poly: List[Tuple[float, float]]) -> bool:
        x, y = lon, lat
        inside = False
        n = len(poly)
        if n == 0:
            return False
        p1x, p1y = poly[0]
        for i in range(n + 1):
            p2x, p2y = poly[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y
        return inside

    def get_district_layer(self, date_val: datetime.date) -> Dict[str, Any]:
        grid_objects = self._resolve_grid_objects(date_val)
        try:
            regions = self.repository.get_spatial_regions()
        except Exception as e:
            logger.warning(f"Repository failed to retrieve spatial regions: {str(e)}")
            regions = []

        features = []
        for reg in regions:
            poly_points = self._parse_wkt_polygon(reg["geom_wkt"])
            if not poly_points:
                continue

            district_grids = [obj.snapshot for obj in grid_objects if self._point_in_polygon(obj.latitude, obj.longitude, poly_points)]
            if not district_grids:
                continue

            count = len(district_grids)
            avg_max_t = sum(s.max_temperature for s in district_grids) / count
            avg_min_t = sum(s.min_temperature for s in district_grids) / count
            tot_rainfall = sum(s.rainfall for s in district_grids)
            avg_risk = sum(s.risk_score for s in district_grids) / count

            status = "NORMAL"
            if any(s.status == "CRITICAL" for s in district_grids):
                status = "CRITICAL"
            elif any(s.status == "WARNING" for s in district_grids):
                status = "WARNING"

            geojson_coords = [[ [pt[0], pt[1]] for pt in poly_points ]]

            features.append({
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": geojson_coords},
                "properties": {
                    "district": reg["district"],
                    "state": reg["state"],
                    "grid_count": reg["grid_count"],
                    "active_snapshots_count": count,
                    "average_max_temperature": round(avg_max_t, 4),
                    "average_min_temperature": round(avg_min_t, 4),
                    "total_rainfall": round(tot_rainfall, 4),
                    "average_risk_score": round(avg_risk, 4),
                    "status": status,
                    "confidence_percentage": 94.0,
                    "data_quality_score": 0.95
                }
            })

        return {"type": "FeatureCollection", "features": features}
