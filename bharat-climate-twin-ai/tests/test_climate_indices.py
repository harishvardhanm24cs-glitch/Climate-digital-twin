import os
import sys
import datetime
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.timeline_manager import TimelineManager
from climate_twin_core.state_engine.grid_repository import GridCell, GridRepository
from climate_twin_core.state_engine.query_engine import TwinQueryEngine

from module3_climate_indices.backend.rainfall_indices import RainfallIndicesCalculator
from module3_climate_indices.backend.temperature_indices import TemperatureIndicesCalculator
from module3_climate_indices.backend.regional_indices import RegionalIndicesCalculator
from module3_climate_indices.backend.indices_statistics import IndicesStatisticsCalculator
from module3_climate_indices.backend.indices_validator import ClimateIndicesValidator
from module3_climate_indices.backend.indices_engine import ClimateIndicesEngine

NOW = datetime.datetime.now(datetime.timezone.utc)


class TestClimateIndices(unittest.TestCase):
    def setUp(self):
        # Setup mock TwinQueryEngine
        self.db_mock = MagicMock()
        self.state_repo = StateRepository(self.db_mock)
        self.state_manager = StateManager(self.state_repo)
        
        self.grid_repo = GridRepository()
        self.grid_repo.register(GridCell("TN_0800_7600", 8.0, 76.0, "POINT(76.0 8.0)", "Kanyakumari"))
        self.grid_repo.register(GridCell("TN_1100_7800", 11.0, 78.0, "POINT(78.0 11.0)", "Trichy"))
        
        self.timeline_manager = TimelineManager(self.state_manager, self.state_repo, "state_history/test_indices")
        self.query_engine = TwinQueryEngine(self.state_manager, self.timeline_manager, self.grid_repo)
        
        # Seed cache states
        self.baseline = [
            StateSnapshot("TN_0800_7600", NOW, 12.0, 32.0, 24.0, 0.9, "CURRENT"),
            StateSnapshot("TN_1100_7800", NOW, 40.0, 38.0, 26.0, 2.5, "WARNING"),
        ]
        self.state_manager.active_states = {s.grid_id: s for s in self.baseline}
        
        self.engine = ClimateIndicesEngine(self.query_engine)

    def tearDown(self):
        # Clean up files created during runs
        for filename in ["climate_indices.json", "district_indices.json", "rainfall_indices.json", "temperature_indices.json", "climate_index_statistics.json"]:
            for path in [os.path.join("module3_climate_indices/reports", filename), os.path.join("reports", filename)]:
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        pass

    # ─────────────────────────────────────────────
    # RainfallIndicesCalculator Tests
    # ─────────────────────────────────────────────

    def test_rainfall_streaks(self):
        rainfalls = [0.0, 0.0, 5.0, 12.0, 0.0, 0.0, 0.0, 20.0]
        streaks = RainfallIndicesCalculator.calculate_streaks(rainfalls)
        self.assertEqual(streaks["consecutive_wet_days"], 2)
        self.assertEqual(streaks["consecutive_dry_days"], 3)

    def test_rainfall_indices_compute(self):
        rainfalls = [5.0] * 10
        res = RainfallIndicesCalculator.compute(rainfalls)
        self.assertEqual(res["daily_rainfall"], 5.0)
        self.assertEqual(res["rainfall_7_day"], 5.0)
        self.assertEqual(res["rainfall_30_day"], 5.0)
        self.assertEqual(res["consecutive_wet_days"], 10)

    # ─────────────────────────────────────────────
    # TemperatureIndicesCalculator Tests
    # ─────────────────────────────────────────────

    def test_temperature_indices_compute(self):
        max_temps = [32.0, 34.0, 36.0, 38.0]
        min_temps = [22.0, 24.0, 22.0, 24.0]
        res = TemperatureIndicesCalculator.compute(max_temps, min_temps, threshold=35.0)
        self.assertEqual(res["daily_mean_temperature"], 31.0)
        self.assertEqual(res["temperature_range"], 14.0)
        self.assertEqual(res["maximum_temperature"], 38.0)
        self.assertEqual(res["heat_stress_indicator"], 2)

    # ─────────────────────────────────────────────
    # Regional & Stats Tests
    # ─────────────────────────────────────────────

    def test_regional_indices(self):
        calc = RegionalIndicesCalculator(self.grid_repo)
        res = calc.compute(self.baseline)
        self.assertIn("Kanyakumari", res["districts"])
        self.assertEqual(res["districts"]["Kanyakumari"]["district_mean_rainfall"], 12.0)
        self.assertEqual(res["rankings"]["temperature_ranking"][0]["district"], "Trichy")

    def test_indices_statistics(self):
        vals = [10.0, 20.0, 30.0]
        stats = IndicesStatisticsCalculator.compute_summary(vals)
        self.assertEqual(stats["mean"], 20.0)
        self.assertEqual(stats["std_dev"], 10.0)

    # ─────────────────────────────────────────────
    # Pipeline Execution Tests
    # ─────────────────────────────────────────────

    def test_indices_pipeline_execution(self):
        res = self.engine.run_indices_pipeline()
        self.assertEqual(res["validation_status"], "PASS")
        
        # Verify files were persisted
        self.assertTrue(os.path.exists("reports/climate_indices.json"))
        self.assertTrue(os.path.exists("reports/district_indices.json"))
        self.assertTrue(os.path.exists("reports/rainfall_indices.json"))
        self.assertTrue(os.path.exists("reports/temperature_indices.json"))
        self.assertTrue(os.path.exists("reports/climate_index_statistics.json"))


if __name__ == "__main__":
    unittest.main()
