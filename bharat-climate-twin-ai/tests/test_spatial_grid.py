import sys
import os
import datetime
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.grid_repository import GridCell, GridRepository
from climate_twin_core.state_engine.spatial_index import SpatialIndex
from climate_twin_core.state_engine.geojson_generator import GeoJSONGenerator
from climate_twin_core.state_engine.grid_manager import SpatialClimateGridManager


class TestGridRepository(unittest.TestCase):
    def setUp(self):
        self.repo = GridRepository()
        self.repo.register(GridCell("TN_0800_7600", 8.0, 76.0, "POINT(76.0 8.0)"))
        self.repo.register(GridCell("TN_0825_7625", 8.25, 76.25, "POINT(76.25 8.25)"))

    def test_count(self):
        self.assertEqual(self.repo.count(), 2)

    def test_get_by_id(self):
        cell = self.repo.get_by_id("TN_0800_7600")
        self.assertIsNotNone(cell)
        self.assertEqual(cell.latitude, 8.0)

    def test_get_by_region(self):
        cells = self.repo.get_by_region(7.9, 8.1, 75.9, 76.1)
        self.assertEqual(len(cells), 1)
        self.assertEqual(cells[0].grid_id, "TN_0800_7600")

    def test_bounding_box(self):
        bbox = self.repo.get_bounding_box()
        self.assertIsNotNone(bbox)
        self.assertEqual(bbox["min_lat"], 8.0)
        self.assertEqual(bbox["max_lat"], 8.25)


class TestSpatialIndex(unittest.TestCase):
    def setUp(self):
        repo = GridRepository()
        repo.register(GridCell("TN_0800_7600", 8.0, 76.0, "POINT(76.0 8.0)"))
        repo.register(GridCell("TN_1100_7800", 11.0, 78.0, "POINT(78.0 11.0)"))
        self.index = SpatialIndex(repo)

    def test_bbox_query(self):
        cells = self.index.bbox_query(7.9, 8.1, 75.9, 76.1)
        self.assertEqual(len(cells), 1)

    def test_nearest(self):
        cell = self.index.nearest(10.9, 78.1)
        self.assertEqual(cell.grid_id, "TN_1100_7800")

    def test_coverage_summary(self):
        summary = self.index.coverage_summary()
        self.assertIn("total_cells", summary)
        self.assertEqual(summary["total_cells"], 2)
        self.assertEqual(summary["crs"], "EPSG:4326 WGS84")


class TestGeoJSONGenerator(unittest.TestCase):
    def setUp(self):
        repo = GridRepository()
        repo.register(GridCell("TN_0800_7600", 8.0, 76.0, "POINT(76.0 8.0)"))
        self.gen = GeoJSONGenerator(repo)

    def test_point_collection_structure(self):
        result = self.gen.generate_point_collection()
        self.assertEqual(result["type"], "FeatureCollection")
        self.assertEqual(len(result["features"]), 1)
        f = result["features"][0]
        self.assertEqual(f["geometry"]["type"], "Point")
        self.assertIn("grid_id", f["properties"])

    def test_polygon_collection_structure(self):
        result = self.gen.generate_polygon_collection()
        self.assertEqual(result["type"], "FeatureCollection")
        f = result["features"][0]
        self.assertEqual(f["geometry"]["type"], "Polygon")


class TestSpatialClimateGridManager(unittest.TestCase):
    def test_build_grid_mesh(self):
        manager = SpatialClimateGridManager()
        count = manager.build_grid_mesh()
        self.assertGreater(count, 400)

    def test_run_pipeline_exports(self):
        manager = SpatialClimateGridManager()
        result = manager.run_pipeline()
        self.assertIn("geojson_path", result)
        self.assertTrue(os.path.exists(result["geojson_path"]))
        self.assertTrue(os.path.exists(result["metadata_path"]))


if __name__ == "__main__":
    unittest.main()
