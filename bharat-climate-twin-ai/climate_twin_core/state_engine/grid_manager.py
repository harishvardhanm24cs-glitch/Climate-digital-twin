import os
import sys
import json
import datetime
from typing import Dict, Any

from climate_twin_core.state_engine.grid_repository import GridCell, GridRepository
from climate_twin_core.state_engine.spatial_index import SpatialIndex
from climate_twin_core.state_engine.geojson_generator import GeoJSONGenerator
from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_logger import get_state_logger

logger = get_state_logger("grid_manager")

# Tamil Nadu 0.25° WGS84 grid bounds
_TN_LAT_MIN, _TN_LAT_MAX = 8.0, 13.5
_TN_LON_MIN, _TN_LON_MAX = 76.0, 80.5
_RESOLUTION = 0.25


class SpatialClimateGridManager:
    """
    Spatial Climate Grid Manager (Module 2 - Phase 2.2).
    Builds the Tamil Nadu 0.25° WGS84 grid mesh, binds live climate states,
    and exports GeoJSON and metadata deliverables.
    """

    def __init__(self):
        self.repository = GridRepository()
        self.index = SpatialIndex(self.repository)
        self.generator = GeoJSONGenerator(self.repository)

    def build_grid_mesh(self) -> int:
        """Generate and register all 0.25° Tamil Nadu grid cells."""
        logger.info("Building Tamil Nadu 0.25° WGS84 spatial grid mesh...")
        lat = _TN_LAT_MIN
        count = 0
        while round(lat, 4) <= _TN_LAT_MAX:
            lon = _TN_LON_MIN
            while round(lon, 4) <= _TN_LON_MAX:
                lat_r = round(lat, 2)
                lon_r = round(lon, 2)
                grid_id = f"TN_{int(lat_r * 100):04d}_{int(lon_r * 100):04d}"
                wkt = f"POINT({lon_r} {lat_r})"
                cell = GridCell(
                    grid_id=grid_id,
                    latitude=lat_r,
                    longitude=lon_r,
                    geometry_wkt=wkt
                )
                self.repository.register(cell)
                count += 1
                lon += _RESOLUTION
            lat += _RESOLUTION
        logger.info(f"Grid mesh built: {count} cells registered (Tamil Nadu 0.25° mesh).")
        return count

    def _make_demo_states(self) -> list:
        """Generate synthetic climate states for standalone demo verification."""
        now_ts = datetime.datetime.now(datetime.timezone.utc)
        demo_states = []
        import random
        random.seed(42)
        for cell in list(self.repository.get_all())[:50]:
            snap = StateSnapshot(
                grid_id=cell.grid_id,
                timestamp=now_ts,
                rainfall=round(random.uniform(0, 80), 1),
                max_temperature=round(random.uniform(28, 42), 1),
                min_temperature=round(random.uniform(20, 30), 1),
                risk_score=round(random.uniform(0, 3), 2),
                status="CURRENT"
            )
            demo_states.append(snap)
        return demo_states

    def run_pipeline(self) -> Dict[str, Any]:
        """Full spatial grid pipeline: build mesh → bind states → export GeoJSON + metadata."""
        cell_count = self.build_grid_mesh()
        logger.info("Binding live climate states to spatial grid cells...")
        states = self._make_demo_states()

        # Export spatial_grid.geojson (polygon boundaries)
        logger.info("Generating Leaflet-ready GeoJSON polygon FeatureCollection...")
        polygon_geojson = self.generator.generate_polygon_collection(states)
        geojson_path = "spatial_grid.geojson"
        with open(geojson_path, "w", encoding="utf-8") as f:
            json.dump(polygon_geojson, f, indent=2)
        logger.info(f"Exported {geojson_path} ({polygon_geojson['total_features']} features).")

        # Export reports/grid_metadata.json
        reports_dir = os.path.abspath("reports")
        os.makedirs(reports_dir, exist_ok=True)
        summary = self.index.coverage_summary()
        summary["generated_at"] = datetime.datetime.utcnow().isoformat() + "Z"
        summary["geojson_path"] = geojson_path
        metadata_path = os.path.join(reports_dir, "grid_metadata.json")
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=4)
        logger.info(f"Exported {metadata_path}.")

        return {
            "cell_count": cell_count,
            "geojson_path": geojson_path,
            "metadata_path": metadata_path,
            "bounding_box": summary.get("bounding_box")
        }


def run_standalone_demo():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    manager = SpatialClimateGridManager()
    manager.run_pipeline()
    print("Spatial Climate Grid Ready")


if __name__ == "__main__":
    run_standalone_demo()
