import os
import sys
import unittest
import datetime
from unittest.mock import MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.grid_repository import GridCell, GridRepository
from climate_twin_core.state_engine.query_engine import TwinQueryEngine
from module3_feature_engineering.backend.feature_repository import ClimateFeatureRepository
from module3_feature_engineering.backend.feature_engine import ClimateFeatureEngine
from module3_feature_engineering.backend.feature_manager import ClimateFeatureManager


class TestClimateFeatureEngineering(unittest.TestCase):
    def setUp(self):
        # Setup mock TwinQueryEngine
        self.mock_query_engine = MagicMock(spec=TwinQueryEngine)
        
        self.sample_snapshot = StateSnapshot(
            grid_id="TN_0800_7600",
            timestamp=datetime.datetime.now(datetime.timezone.utc),
            rainfall=25.0,
            max_temperature=36.0,
            min_temperature=22.0,
            risk_score=1.5,
            status="NORMAL"
        )
        self.mock_query_engine.query_current_state.return_value = [self.sample_snapshot]
        
        # Grid repo registry lookup
        self.grid_repo = GridRepository()
        self.grid_repo.register(GridCell("TN_0800_7600", 8.0, 76.0, "POINT(76.0 8.0)", "Kanyakumari"))
        self.mock_query_engine.grid_repository = self.grid_repo

        self.repo = ClimateFeatureRepository(self.mock_query_engine)
        self.engine = ClimateFeatureEngine(self.repo)

    def tearDown(self):
        # Clean up files created during runs
        for filename in ["ai_ready_dataset.csv", "ai_ready_dataset.parquet"]:
            path = os.path.join("module3_feature_engineering/datasets", filename)
            if os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass
        for filename in ["feature_metadata.json", "feature_schema.json", "feature_statistics.json", "feature_validation_report.json"]:
            path = os.path.join("module3_feature_engineering/reports", filename)
            if os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass

    def test_feature_generation_dataframe(self):
        df = self.engine.generate_features_dataframe([self.sample_snapshot])
        self.assertEqual(len(df), 1)
        self.assertIn("drought_index", df.columns)
        self.assertIn("rainfall_3_day_average", df.columns)
        self.assertIn("z_score", df.columns)
        self.assertGreater(len(df.columns), 40)

    def test_feature_validation(self):
        df = self.engine.generate_features_dataframe([self.sample_snapshot])
        report = self.engine.validator.validate_dataset(df)
        self.assertEqual(report["validation_status"], "PASS")
        self.assertEqual(report["missing_nan_count"], 0)

    def test_feature_statistics(self):
        df = self.engine.generate_features_dataframe([self.sample_snapshot])
        stats = self.engine.statistics_engine.compute_statistics(df)
        self.assertGreater(stats["total_features_analyzed"], 30)

    def test_feature_manager_pipeline(self):
        # Instantiate a manager with pre-configured mock registry if needed
        manager = ClimateFeatureManager()
        df = manager.execute_feature_pipeline()
        self.assertIsNotNone(df)
        self.assertEqual(len(df), 5)


if __name__ == "__main__":
    unittest.main()
