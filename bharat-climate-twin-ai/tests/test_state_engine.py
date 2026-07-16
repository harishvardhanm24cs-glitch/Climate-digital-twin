import sys
import os
import datetime
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.state_versioning import StateVersioningEngine

class TestStateVersioningEngine(unittest.TestCase):
    def test_increment_version(self):
        self.assertEqual(StateVersioningEngine.increment_version("v1.0.0"), "v1.0.1")
        self.assertEqual(StateVersioningEngine.increment_version("v1.0.9"), "v1.0.10")

    def test_increment_version_no_prefix(self):
        result = StateVersioningEngine.increment_version("1.0.0")
        self.assertTrue(result.startswith("v"))

class TestStateSnapshot(unittest.TestCase):
    def setUp(self):
        self.now = datetime.datetime.now(datetime.timezone.utc)
        self.snap = StateSnapshot("TN_00425", self.now, 21.4, 34.2, 25.0, 1.2, "CURRENT")

    def test_attributes(self):
        self.assertEqual(self.snap.grid_id, "TN_00425")
        self.assertEqual(self.snap.rainfall, 21.4)
        self.assertEqual(self.snap.status, "CURRENT")

    def test_has_changes_detects_diff(self):
        other = StateSnapshot("TN_00425", self.now, 30.0, 34.2, 25.0, 1.2)
        self.assertTrue(self.snap.has_changes(other))

    def test_has_changes_no_diff(self):
        same = StateSnapshot("TN_00425", self.now, 21.4, 34.2, 25.0, 1.2)
        self.assertFalse(self.snap.has_changes(same))

class TestStateManager(unittest.TestCase):
    def setUp(self):
        self.now = datetime.datetime.now(datetime.timezone.utc)
        self.mock_repo = MagicMock()
        self.mock_repo.get_latest_state.return_value = [
            StateSnapshot("TN_00425", self.now, 21.4, 34.2, 25.0, 1.2, "CURRENT"),
            StateSnapshot("IN_GRID_1300_8025", self.now, 14.5, 33.1, 24.0, 0.8, "CURRENT"),
        ]
        self.manager = StateManager(self.mock_repo)

    def test_refresh_states(self):
        count = self.manager.refresh_states(self.now.date())
        self.assertEqual(count, 2)
        self.assertIn("TN_00425", self.manager.active_states)

    def test_get_current_state(self):
        self.manager.refresh_states(self.now.date())
        states = self.manager.get_current_state()
        self.assertEqual(len(states), 2)

    def test_export_creates_file(self):
        self.manager.refresh_states(self.now.date())
        self.manager.export_current_state("current_state.json")
        self.assertTrue(os.path.exists("current_state.json"))

if __name__ == "__main__":
    unittest.main()
