import os
import sys
import unittest
import datetime
from unittest.mock import MagicMock

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.spatial_engine import SpatialTwinObject, GeospatialTwinEngine

class TestGeospatialTwinEngine(unittest.TestCase):
    def setUp(self):
        # Mock dependencies
        self.mock_db = MagicMock()
        self.repo = MagicMock(spec=StateRepository)
        self.repo.db = self.mock_db
        
        self.manager = StateManager(self.repo)
        self.engine = GeospatialTwinEngine(self.manager, self.repo)
        
        self.test_date = datetime.date(2026, 6, 25)
        self.test_datetime = datetime.datetime(2026, 6, 25, 12, 0, 0)

    def test_spatial_twin_object_geojson(self):
        """Verify SpatialTwinObject converts to GeoJSON Feature correct format."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0, version=2)
        obj = SpatialTwinObject(snap, 13.0, 80.0, "POINT(80.0 13.0)")
        
        feature = obj.to_geojson_feature()
        self.assertEqual(feature["type"], "Feature")
        self.assertEqual(feature["geometry"]["type"], "Point")
        self.assertEqual(feature["geometry"]["coordinates"], [80.0, 13.0])
        self.assertEqual(feature["properties"]["grid_id"], "GRID_01")
        self.assertEqual(feature["properties"]["rainfall"], 10.0)
        self.assertEqual(feature["properties"]["status"], "NORMAL")
        self.assertEqual(feature["properties"]["version"], 2)

    def test_generate_geojson(self):
        """Verify GeospatialTwinEngine exports standard Leaflet-ready GeoJSON."""
        snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0)
        snap2 = StateSnapshot("GRID_02", self.test_datetime, 20.0, 42.0, 26.0, 2.5) # WARNING status
        
        self.manager.active_states = {"GRID_01": snap1, "GRID_02": snap2}
        
        # Setup mock coordinates in DB
        self.repo.get_grid_coordinates.return_value = {
            "GRID_01": (13.0, 80.0, "SRID=4326;POINT(80.0 13.0)"),
            "GRID_02": (11.0, 77.0, "SRID=4326;POINT(77.0 11.0)")
        }
        
        geojson = self.engine.generate_geojson(self.test_date)
        
        self.assertEqual(geojson["type"], "FeatureCollection")
        self.assertEqual(len(geojson["features"]), 2)
        
        f1 = next(f for f in geojson["features"] if f["properties"]["grid_id"] == "GRID_01")
        f2 = next(f for f in geojson["features"] if f["properties"]["grid_id"] == "GRID_02")
        
        self.assertEqual(f1["geometry"]["coordinates"], [80.0, 13.0])
        self.assertEqual(f1["properties"]["status"], "NORMAL")
        self.assertEqual(f2["geometry"]["coordinates"], [77.0, 11.0])
        self.assertEqual(f2["properties"]["status"], "WARNING")

    def test_get_spatial_metadata(self):
        """Verify coordinate bounding boxes and centers are computed."""
        snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0)
        snap2 = StateSnapshot("GRID_02", self.test_datetime, 20.0, 42.0, 26.0, 2.5)
        
        self.manager.active_states = {"GRID_01": snap1, "GRID_02": snap2}
        self.repo.get_grid_coordinates.return_value = {
            "GRID_01": (13.0, 80.0, "SRID=4326;POINT(80.0 13.0)"),
            "GRID_02": (11.0, 77.0, "SRID=4326;POINT(77.0 11.0)")
        }
        
        meta = self.engine.get_spatial_metadata(self.test_date)
        self.assertEqual(meta["grid_count"], 2)
        
        bbox = meta["bounding_box"]
        self.assertEqual(bbox["min_latitude"], 11.0)
        self.assertEqual(bbox["max_latitude"], 13.0)
        self.assertEqual(bbox["min_longitude"], 77.0)
        self.assertEqual(bbox["max_longitude"], 80.0)
        
        # Center should be averages
        self.assertEqual(meta["center"], [12.0, 78.5])

    def test_generate_slippy_map_tile(self):
        """Verify slippy map rendering draws PNG bytes starting with the PNG magic header."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0)
        self.manager.active_states = {"GRID_01": snap}
        
        # Grid cell located at (13.0, 80.0)
        # Slippy map tile zoom=8, x=184, y=117 covers:
        # longitude: 78.75 to 80.156
        # latitude: 12.55 to 13.92
        # So (13.0, 80.0) falls inside this tile!
        self.repo.get_grid_coordinates.return_value = {
            "GRID_01": (13.0, 80.0, "SRID=4326;POINT(80.0 13.0)")
        }
        
        tile_bytes = self.engine.generate_tile(self.test_date, zoom=8, x=184, y=117)
        self.assertIsInstance(tile_bytes, bytes)
        self.assertTrue(len(tile_bytes) > 0)
        
        # Verify PNG Magic Header bytes (\x89PNG\r\n\x1a\n)
        self.assertEqual(tile_bytes[:8], b"\x89PNG\r\n\x1a\n")

    def test_get_district_layer_aggregation(self):
        """Verify active grid cell snapshots are aggregated inside region polygons."""
        # 1. Setup mock administrative region (a 2x2 deg box representing Chennai bounds)
        # Coordinates vertices: (79.0, 12.0), (81.0, 12.0), (81.0, 14.0), (79.0, 14.0)
        self.repo.get_spatial_regions.return_value = [
            {
                "district": "Chennai",
                "state": "Tamil Nadu",
                "grid_count": 10,
                "geom_wkt": "POLYGON((79.0 12.0, 81.0 12.0, 81.0 14.0, 79.0 14.0, 79.0 12.0))"
            }
        ]

        # 2. Setup active snapshots:
        # GRID_01 inside polygon (13.0, 80.0)
        # GRID_02 outside polygon (11.0, 77.0)
        snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 30.0, 20.0, 1.0)
        snap2 = StateSnapshot("GRID_02", self.test_datetime, 50.0, 45.0, 25.0, 4.5) # critical, but outside
        
        self.manager.active_states = {"GRID_01": snap1, "GRID_02": snap2}
        self.repo.get_grid_coordinates.return_value = {
            "GRID_01": (13.0, 80.0, "SRID=4326;POINT(80.0 13.0)"),
            "GRID_02": (11.0, 77.0, "SRID=4326;POINT(77.0 11.0)")
        }

        # Generate district layer
        geojson = self.engine.get_district_layer(self.test_date)
        
        self.assertEqual(geojson["type"], "FeatureCollection")
        self.assertEqual(len(geojson["features"]), 1)
        
        feat = geojson["features"][0]
        self.assertEqual(feat["geometry"]["type"], "Polygon")
        self.assertEqual(feat["properties"]["district"], "Chennai")
        self.assertEqual(feat["properties"]["active_snapshots_count"], 1) # Only GRID_01 aggregated
        self.assertEqual(feat["properties"]["average_max_temperature"], 30.0)
        self.assertEqual(feat["properties"]["total_rainfall"], 10.0)
        self.assertEqual(feat["properties"]["status"], "NORMAL") # GRID_01 normal status

if __name__ == "__main__":
    unittest.main()
