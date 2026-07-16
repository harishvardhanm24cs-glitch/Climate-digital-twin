import sys
import os
import datetime
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.sync_manager import StateSynchronizationManager


class TestStateSynchronizationManager(unittest.TestCase):
    def setUp(self):
        self.manager = StateSynchronizationManager()

    def test_sync_cycle_returns_event(self):
        event = self.manager.run_sync_cycle()
        self.assertIn("sync_id", event)
        self.assertEqual(event["status"], "SUCCESS")

    def test_sync_cycle_detects_updates(self):
        event = self.manager.run_sync_cycle()
        self.assertGreater(event["counts"]["updated"], 0)

    def test_sync_cycle_detects_additions(self):
        event = self.manager.run_sync_cycle()
        self.assertGreater(event["counts"]["added"], 0)

    def test_sync_cycle_has_duration(self):
        event = self.manager.run_sync_cycle()
        self.assertGreater(event["duration_seconds"], 0)

    def test_sync_report_exported(self):
        self.manager.run_sync_cycle()
        self.assertTrue(os.path.exists(os.path.join("reports", "sync_report.json")))

    def test_version_incremented_on_change(self):
        self.manager.run_sync_cycle()
        # TN_0800_7600 should be version 2 after update
        self.assertIn("TN_0800_7600", self.manager._active_states)
        self.assertEqual(self.manager._active_states["TN_0800_7600"].version, 2)


if __name__ == "__main__":
    unittest.main()
