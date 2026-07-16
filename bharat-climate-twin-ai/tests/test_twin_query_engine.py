import os
import sys
import datetime
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.timeline_manager import TimelineManager
from climate_twin_core.state_engine.grid_repository import GridCell, GridRepository
from climate_twin_core.state_engine.query_engine import TwinQueryEngine

NOW = datetime.datetime.now(datetime.timezone.utc)
TODAY = datetime.date.today()


class TestTwinQueryEngine(unittest.TestCase):
    def setUp(self):
        self.db_mock = MagicMock()
        self.state_repo = StateRepository(self.db_mock)
        self.state_manager = StateManager(self.state_repo)
        
        # Grid repository
        self.grid_repo = GridRepository()
        self.grid_repo.register(GridCell("TN_0800_7600", 8.0, 76.0, "POINT(76.0 8.0)", "Kanyakumari"))
        self.grid_repo.register(GridCell("TN_1100_7800", 11.0, 78.0, "POINT(78.0 11.0)", "Trichy"))
        
        # Timeline manager
        self.timeline_manager = TimelineManager(self.state_manager, self.state_repo, "state_history/test_query")
        
        # Query engine
        self.query_engine = TwinQueryEngine(self.state_manager, self.timeline_manager, self.grid_repo)

        # Baseline states
        self.states = [
            StateSnapshot("TN_0800_7600", NOW, 15.0, 33.0, 24.0, 1.0, "CURRENT"),
            StateSnapshot("TN_1100_7800", NOW, 0.0, 39.0, 27.0, 2.0, "WARNING"),
        ]
        self.state_manager.active_states = {s.grid_id: s for s in self.states}

    def test_query_current_state(self):
        res = self.query_engine.query_current_state()
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0].grid_id, "TN_0800_7600")

    def test_query_grid_state_success(self):
        res = self.query_engine.query_grid_state("TN_1100_7800")
        self.assertIsNotNone(res)
        self.assertEqual(res.max_temperature, 39.0)

    def test_query_grid_state_not_found(self):
        res = self.query_engine.query_grid_state("TN_MISSING")
        self.assertIsNone(res)

    def test_query_regional_state(self):
        # Bounding box containing only TN_0800_7600 (lat 8, lon 76)
        res = self.query_engine.query_regional_state(7.9, 9.0, 75.9, 77.0)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].grid_id, "TN_0800_7600")

    def test_query_historical_state(self):
        # Mock timeline historical_query response
        mock_history = [
            StateSnapshot("TN_0800_7600", NOW - datetime.timedelta(days=1), 10.0, 32.0, 23.5, 0.8, "CURRENT")
        ]
        self.timeline_manager.historical_query = MagicMock(return_value=mock_history)
        
        res = self.query_engine.query_historical_state("TN_0800_7600", TODAY - datetime.timedelta(days=1), TODAY)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].rainfall, 10.0)
        self.timeline_manager.historical_query.assert_called_once()


if __name__ == "__main__":
    unittest.main()
