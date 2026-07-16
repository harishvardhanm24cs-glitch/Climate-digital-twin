import unittest
import datetime
from unittest.mock import MagicMock

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from ai_engine.intelligence.intelligence_config import ClimateIntelligenceConfig
from ai_engine.intelligence.intelligence_repository import ClimateIntelligenceRepository
from ai_engine.intelligence.intelligence_engine import ClimateIntelligenceEngine
from ai_engine.intelligence.intelligence_manager import ClimateIntelligenceManager
from ai_engine.intelligence.event_dispatcher import EventDispatcher, EventTypes

class TestClimateIntelligenceModule(unittest.TestCase):
    def setUp(self):
        self.mock_manager = MagicMock()
        self.mock_repo = MagicMock()
        
        self.sample_snapshot = StateSnapshot(
            grid_id="TEST_GRID_001",
            timestamp=datetime.datetime.utcnow(),
            rainfall=25.0,
            max_temperature=34.5,
            min_temperature=22.0,
            risk_score=1.5,
            status="NORMAL"
        )
        self.mock_manager.get_current_state.return_value = [self.sample_snapshot]
        
        self.intel_repo = ClimateIntelligenceRepository(self.mock_manager, self.mock_repo)
        self.config = ClimateIntelligenceConfig()
        self.dispatcher = EventDispatcher()
        self.engine = ClimateIntelligenceEngine(config=self.config, repository=self.intel_repo, dispatcher=self.dispatcher)

    def test_repository_get_current_state(self):
        states = self.intel_repo.get_current_state()
        self.assertEqual(len(states), 1)
        self.assertEqual(states[0].grid_id, "TEST_GRID_001")

    def test_engine_state_validation(self):
        report = self.engine.validate_state([self.sample_snapshot])
        self.assertEqual(report.total_grids_validated, 1)
        self.assertEqual(report.passed_count, 1)
        self.assertEqual(len(report.issues), 0)

    def test_engine_quality_assessment(self):
        report = self.engine.validate_state([self.sample_snapshot])
        metrics = self.engine.calculate_quality_metrics([self.sample_snapshot], report)
        self.assertGreater(metrics.overall_readiness_score, 0.5)
        self.assertEqual(metrics.completeness_score, 1.0)

    def test_event_dispatcher_pub_sub(self):
        callback_mock = MagicMock()
        self.dispatcher.subscribe(EventTypes.NEW_STATE, callback_mock)
        notified = self.dispatcher.dispatch(EventTypes.NEW_STATE, {"test": "data"})
        self.assertEqual(notified, 1)
        callback_mock.assert_called_once_with({"test": "data"})

    def test_manager_pipeline_execution(self):
        manager = ClimateIntelligenceManager(config=self.config, repository=self.intel_repo, dispatcher=self.dispatcher)
        intel_state = manager.execute_pipeline()
        self.assertIsNotNone(intel_state)
        self.assertEqual(intel_state.metadata.grid_count, 1)

if __name__ == "__main__":
    unittest.main()
