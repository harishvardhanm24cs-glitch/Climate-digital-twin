import os
import sys
import shutil
import datetime
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.timeline_manager import TimelineManager
from climate_twin_core.state_engine.timeline_repository import TimelineRepository
from climate_twin_core.state_engine.state_replay import StateReplayController, PlaybackState

TEST_DIR = os.path.abspath("state_history/test_timeline")
TODAY = datetime.date.today()


class TestHistoricalTimeline(unittest.TestCase):
    def setUp(self):
        # Create a clean test folder
        if os.path.exists(TEST_DIR):
            shutil.rmtree(TEST_DIR)
        
        self.db_mock = MagicMock()
        self.repo = StateRepository(self.db_mock)
        self.state_manager = StateManager(self.repo)
        self.timeline_manager = TimelineManager(
            self.state_manager,
            self.repo,
            history_dir=TEST_DIR
        )
        self.timeline_repo = TimelineRepository(TEST_DIR)

        # Seed state manager with baseline states
        self.baseline = [
            StateSnapshot("TN_0800_7600", datetime.datetime.now(datetime.timezone.utc), 12.0, 32.0, 24.0, 0.9, "CURRENT"),
            StateSnapshot("TN_0825_7625", datetime.datetime.now(datetime.timezone.utc), 18.0, 33.0, 25.0, 1.1, "CURRENT"),
        ]
        self.state_manager.active_states = {s.grid_id: s for s in self.baseline}

    def tearDown(self):
        # Cleanup
        if os.path.exists(TEST_DIR):
            shutil.rmtree(TEST_DIR)

    # ─────────────────────────────────────────────
    # TimelineRepository Tests
    # ─────────────────────────────────────────────

    def test_repo_saves_checkpoint(self):
        path = self.timeline_repo.save_checkpoint(TODAY, self.baseline)
        self.assertTrue(os.path.exists(path))
        loaded = self.timeline_repo.load_checkpoint(TODAY)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0].grid_id, "TN_0800_7600")

    def test_repo_saves_delta(self):
        added = [{"grid_id": "TN_NEW", "rainfall": 5.0, "max_temperature": 34.0, "min_temperature": 26.0, "risk_score": 1.0, "status": "CURRENT"}]
        path = self.timeline_repo.save_delta(TODAY, added=added, removed=[], updated=[])
        self.assertTrue(os.path.exists(path))
        loaded = self.timeline_repo.load_delta(TODAY)
        self.assertEqual(loaded["type"], "delta")
        self.assertEqual(len(loaded["added"]), 1)

    def test_repo_lists_saved_dates(self):
        self.timeline_repo.save_checkpoint(TODAY - datetime.timedelta(days=2), self.baseline)
        self.timeline_repo.save_delta(TODAY - datetime.timedelta(days=1), [], [], [])
        dates = self.timeline_repo.get_saved_dates()
        self.assertEqual(len(dates), 2)
        self.assertEqual(dates[0], TODAY - datetime.timedelta(days=2))
        self.assertEqual(dates[1], TODAY - datetime.timedelta(days=1))

    # ─────────────────────────────────────────────
    # StateReplayController Tests
    # ─────────────────────────────────────────────

    def test_replay_state_transitions(self):
        controller = StateReplayController(
            self.timeline_manager,
            start_date=TODAY - datetime.timedelta(days=5),
            end_date=TODAY
        )
        self.assertEqual(controller.status, PlaybackState.PAUSED)
        controller.play()
        self.assertEqual(controller.status, PlaybackState.PLAYING)
        controller.pause()
        self.assertEqual(controller.status, PlaybackState.PAUSED)
        controller.stop()
        self.assertEqual(controller.status, PlaybackState.STOPPED)
        self.assertEqual(controller.current_date, TODAY - datetime.timedelta(days=5))

    def test_replay_callbacks_fire(self):
        target_date = TODAY - datetime.timedelta(days=5)
        # Update baseline timestamps to match target_date
        target_dt = datetime.datetime.combine(target_date, datetime.time.min, tzinfo=datetime.timezone.utc)
        for s in self.state_manager.active_states.values():
            s.timestamp = target_dt

        controller = StateReplayController(
            self.timeline_manager,
            start_date=target_date,
            end_date=TODAY
        )
        # Capture first checkpoint to make seeking/navigating possible
        self.timeline_manager.capture_snapshot(target_date)

        ticks = []
        def on_tick(date, states):
            ticks.append((date, states))

        controller.register_on_tick(on_tick)
        controller.seek(target_date)

        self.assertEqual(len(ticks), 1)
        self.assertEqual(ticks[0][0], target_date)
        self.assertEqual(len(ticks[0][1]), 2)

    # ─────────────────────────────────────────────
    # TimelineManager Compression/Reconstruction & Analytics Tests
    # ─────────────────────────────────────────────

    def test_checkpoint_and_delta_compression(self):
        d1 = TODAY - datetime.timedelta(days=2)
        d2 = TODAY - datetime.timedelta(days=1)

        # Day 1: Captures full checkpoint (since list is empty)
        d1_dt = datetime.datetime.combine(d1, datetime.time.min, tzinfo=datetime.timezone.utc)
        for s in self.state_manager.active_states.values():
            s.timestamp = d1_dt

        path1 = self.timeline_manager.capture_snapshot(d1)
        self.assertIn("checkpoint", path1)

        # Day 2: Captures delta (since interval of 7 not met)
        d2_dt = datetime.datetime.combine(d2, datetime.time.min, tzinfo=datetime.timezone.utc)
        self.state_manager.active_states["TN_0800_7600"] = StateSnapshot(
            "TN_0800_7600", d2_dt, 25.0, 34.0, 24.5, 1.2, "CURRENT"
        )
        self.state_manager.active_states["TN_0825_7625"] = StateSnapshot(
            "TN_0825_7625", d2_dt, 18.0, 33.0, 25.0, 1.1, "CURRENT"
        )
        path2 = self.timeline_manager.capture_snapshot(d2)
        self.assertIn("delta", path2)

        # Reconstruct Day 2 state and verify it contains updated temperature & rainfall
        # Force database calls to return None so fallback to file reconstruction triggers
        self.db_mock.query.return_value.filter.return_value.order_by.return_value.all.return_value = []
        reconstructed = self.timeline_manager.reconstruct_state(d2)
        grid_map = {s.grid_id: s for s in reconstructed}
        self.assertIn("TN_0800_7600", grid_map)
        self.assertEqual(grid_map["TN_0800_7600"].rainfall, 25.0)
        self.assertEqual(grid_map["TN_0800_7600"].max_temperature, 34.0)

    def test_timeline_comparison_drift(self):
        d1 = TODAY - datetime.timedelta(days=2)
        d2 = TODAY - datetime.timedelta(days=1)

        d1_dt = datetime.datetime.combine(d1, datetime.time.min, tzinfo=datetime.timezone.utc)
        for s in self.state_manager.active_states.values():
            s.timestamp = d1_dt
        self.timeline_manager.capture_snapshot(d1)

        # Update a grid cell to induce drift
        d2_dt = datetime.datetime.combine(d2, datetime.time.min, tzinfo=datetime.timezone.utc)
        self.state_manager.active_states["TN_0800_7600"] = StateSnapshot(
            "TN_0800_7600", d2_dt, 40.0, 36.5, 24.5, 2.5, "WARNING"
        )
        self.state_manager.active_states["TN_0825_7625"] = StateSnapshot(
            "TN_0825_7625", d2_dt, 18.0, 33.0, 25.0, 1.1, "CURRENT"
        )
        self.timeline_manager.capture_snapshot(d2)

        # Force database calls to fail/return None in mock so it falls back to files
        self.db_mock.query.return_value.filter.return_value.order_by.return_value.all.return_value = []

        report = self.timeline_manager.compare_timelines(d1, d2)
        self.assertEqual(report["date1"], d1.isoformat())
        self.assertEqual(report["date2"], d2.isoformat())
        self.assertEqual(report["summary"]["average_max_temp_change"], 2.25)
        self.assertEqual(report["summary"]["average_rainfall_change"], 14.0)


if __name__ == "__main__":
    unittest.main()
