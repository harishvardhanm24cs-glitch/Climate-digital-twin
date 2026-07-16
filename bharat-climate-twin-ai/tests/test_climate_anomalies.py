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

from module3_climate_anomalies.backend.rainfall_anomalies import RainfallAnomalyCalculator
from module3_climate_anomalies.backend.temperature_anomalies import TemperatureAnomalyCalculator
from module3_climate_anomalies.backend.severity_classifier import ClimateSeverityClassifier
from module3_climate_anomalies.backend.regional_anomalies import RegionalAnomalyCalculator
from module3_climate_anomalies.backend.anomaly_statistics import AnomalyStatisticsCalculator
from module3_climate_anomalies.backend.anomaly_validator import ClimateAnomalyValidator
from module3_climate_anomalies.backend.anomaly_engine import ClimateAnomalyEngine

NOW = datetime.datetime.now(datetime.timezone.utc)


class TestClimateAnomalies(unittest.TestCase):
    def setUp(self):
        # Setup mock TwinQueryEngine
        self.db_mock = MagicMock()
        self.state_repo = StateRepository(self.db_mock)
        self.state_manager = StateManager(self.state_repo)
        
        self.grid_repo = GridRepository()
        self.grid_repo.register(GridCell("TN_0800_7600", 8.0, 76.0, "POINT(76.0 8.0)", "Kanyakumari"))
        self.grid_repo.register(GridCell("TN_1100_7800", 11.0, 78.0, "POINT(78.0 11.0)", "Trichy"))
        
        self.timeline_manager = TimelineManager(self.state_manager, self.state_repo, "state_history/test_anomalies")
        self.query_engine = TwinQueryEngine(self.state_manager, self.timeline_manager, self.grid_repo)
        
        # Seed cache states
        self.baseline = [
            StateSnapshot("TN_0800_7600", NOW, 12.0, 32.0, 24.0, 0.9, "CURRENT"),
            StateSnapshot("TN_1100_7800", NOW, 40.0, 38.0, 26.0, 2.5, "WARNING"),
        ]
        self.state_manager.active_states = {s.grid_id: s for s in self.baseline}
        
        self.engine = ClimateAnomalyEngine(self.query_engine)

    def tearDown(self):
        # Clean up files created during runs
        for filename in ["rainfall_anomalies.json", "temperature_anomalies.json", "district_anomalies.json", "anomaly_summary.json", "anomaly_statistics.json"]:
            for path in [os.path.join("module3_climate_anomalies/reports", filename), os.path.join("reports", filename)]:
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        pass

    # ─────────────────────────────────────────────
    # RainfallAnomalyCalculator Tests
    # ─────────────────────────────────────────────

    def test_rainfall_anomaly_compute(self):
        res = RainfallAnomalyCalculator.compute(current_rain=25.0, hist_mean=15.0, hist_std=5.0)
        self.assertEqual(res["daily_rainfall_anomaly"], 10.0)
        self.assertEqual(res["percentage_difference"], 66.67)
        self.assertEqual(res["rainfall_z_score"], 2.0)

    # ─────────────────────────────────────────────
    # TemperatureAnomalyCalculator Tests
    # ─────────────────────────────────────────────

    def test_temperature_anomaly_compute(self):
        res = TemperatureAnomalyCalculator.compute(
            current_max=36.0, current_min=24.0, hist_max_mean=32.0, hist_min_mean=22.0, hist_std=2.0
        )
        self.assertEqual(res["maximum_temperature_anomaly"], 4.0)
        self.assertEqual(res["minimum_temperature_anomaly"], 2.0)
        self.assertEqual(res["mean_temperature_anomaly"], 3.0)
        self.assertEqual(res["temperature_z_score"], 1.5)

    # ─────────────────────────────────────────────
    # SeverityClassifier Tests
    # ─────────────────────────────────────────────

    def test_severity_classifier(self):
        self.assertEqual(ClimateSeverityClassifier.classify(2.5), "Severely Above Normal")
        self.assertEqual(ClimateSeverityClassifier.classify(1.2), "Above Normal")
        self.assertEqual(ClimateSeverityClassifier.classify(0.0), "Normal")
        self.assertEqual(ClimateSeverityClassifier.classify(-2.5), "Severely Below Normal")

    # ─────────────────────────────────────────────
    # Regional & Stats Tests
    # ─────────────────────────────────────────────

    def test_regional_anomalies(self):
        calc = RegionalAnomalyCalculator(self.grid_repo)
        sample_grid_anom = {
            "TN_0800_7600": {
                "rainfall": {"daily_rainfall_anomaly": 5.0, "rainfall_z_score": 1.0},
                "temperature": {"mean_temperature_anomaly": 1.0, "temperature_z_score": 0.5}
            }
        }
        res = calc.compute(sample_grid_anom)
        self.assertIn("Kanyakumari", res["districts"])
        self.assertEqual(res["districts"]["Kanyakumari"]["district_rain_anomaly"], 5.0)
        self.assertEqual(res["regional_severity_summary"], "Slightly Above Normal")

    def test_anomaly_statistics(self):
        vals = [-1.0, 0.0, 1.0]
        stats = AnomalyStatisticsCalculator.compute_summary(vals)
        self.assertEqual(stats["mean"], 0.0)
        self.assertEqual(stats["std_dev"], 1.0)

    # ─────────────────────────────────────────────
    # Pipeline Execution Tests
    # ─────────────────────────────────────────────

    def test_anomaly_pipeline_execution(self):
        res = self.engine.run_anomaly_pipeline()
        self.assertEqual(res["validation_status"], "PASS")
        
        # Verify files were persisted
        self.assertTrue(os.path.exists("reports/rainfall_anomalies.json"))
        self.assertTrue(os.path.exists("reports/temperature_anomalies.json"))
        self.assertTrue(os.path.exists("reports/district_anomalies.json"))
        self.assertTrue(os.path.exists("reports/anomaly_summary.json"))
        self.assertTrue(os.path.exists("reports/anomaly_statistics.json"))


if __name__ == "__main__":
    unittest.main()
