import os
import sys
import json
import unittest
import shutil
import tempfile
import datetime
from unittest.mock import MagicMock

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.timeline_manager import TimelineManager

class TestHistoricalTimelineEngine(unittest.TestCase):
    def setUp(self):
        # Create temp dir for timeline storage
        self.temp_dir = tempfile.mkdtemp()
        self.timeline_dir = os.path.join(self.temp_dir, "timeline")

        # Mock repository
        self.mock_db = MagicMock()
        self.repo = MagicMock(spec=StateRepository)
        self.repo.db = self.mock_db
        
        self.manager = StateManager(self.repo)
        self.timeline = TimelineManager(
            self.manager, self.repo, history_dir=self.timeline_dir
        )
        # Force a short interval for testing checkpoints (e.g. 3)
        self.timeline.checkpoint_interval = 3

        # Dates
        self.d1 = datetime.date(2026, 6, 1)
        self.d2 = datetime.date(2026, 6, 2)
        self.d3 = datetime.date(2026, 6, 3)
        self.d4 = datetime.date(2026, 6, 4)

        self.dt1 = datetime.datetime.combine(self.d1, datetime.time(12, 0))
        self.dt2 = datetime.datetime.combine(self.d2, datetime.time(12, 0))
        self.dt3 = datetime.datetime.combine(self.d3, datetime.time(12, 0))
        self.dt4 = datetime.datetime.combine(self.d4, datetime.time(12, 0))

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_checkpoint_and_delta_capture(self):
        """Verify that snapshots are captured as checkpoints or deltas to save space."""
        # 1. Day 1: Captures a full checkpoint (no checkpoints exist)
        snap1 = StateSnapshot("GRID_01", self.dt1, 10.0, 30.0, 20.0, 1.0)
        self.manager.active_states = {"GRID_01": snap1}
        
        file1 = self.timeline.capture_snapshot(self.d1)
        self.assertTrue(os.path.exists(file1))
        self.assertIn("timeline_checkpoint_", file1)
        
        with open(file1, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["type"], "checkpoint")
        self.assertEqual(len(data["snapshots"]), 1)

        # 2. Day 2: Captures a delta file (since checkpoint was just created)
        snap2 = StateSnapshot("GRID_01", self.dt2, 12.0, 31.0, 20.0, 1.2) # updated (rainfall + max_temp + risk)
        self.manager.active_states = {"GRID_01": snap2}
        
        file2 = self.timeline.capture_snapshot(self.d2)
        self.assertTrue(os.path.exists(file2))
        self.assertIn("timeline_delta_", file2)
        
        with open(file2, "r", encoding="utf-8") as f:
            delta_data = json.load(f)
        self.assertEqual(delta_data["type"], "delta")
        self.assertEqual(len(delta_data["updated"]), 1)
        self.assertEqual(delta_data["updated"][0]["grid_id"], "GRID_01")
        self.assertIn("rainfall", delta_data["updated"][0]["fields"])
        self.assertEqual(delta_data["updated"][0]["fields"]["rainfall"], 12.0)

        # 3. Day 3: Captures another delta file
        snap3 = StateSnapshot("GRID_01", self.dt3, 12.0, 31.0, 20.0, 1.2) # unchanged
        self.manager.active_states = {"GRID_01": snap3}
        
        file3 = self.timeline.capture_snapshot(self.d3)
        with open(file3, "r", encoding="utf-8") as f:
            delta_data_3 = json.load(f)
        self.assertEqual(len(delta_data_3["updated"]), 0)

        # 4. Day 4: Forces a new checkpoint (checkpoint_interval is 3, so d1 = chk, d2 = delta, d3 = delta, d4 = chk)
        snap4 = StateSnapshot("GRID_01", self.dt4, 15.0, 32.0, 20.0, 1.5)
        self.manager.active_states = {"GRID_01": snap4}
        
        file4 = self.timeline.capture_snapshot(self.d4)
        self.assertIn("timeline_checkpoint_", file4)

    def test_state_reconstruction(self):
        """Verify that state of all cells is reconstructed accurately by playing deltas over checkpoints."""
        # Save sequence of days
        # Day 1: Checkpoint (GRID_01, GRID_02)
        s1_d1 = StateSnapshot("GRID_01", self.dt1, 10.0, 30.0, 20.0, 1.0)
        s2_d1 = StateSnapshot("GRID_02", self.dt1, 5.0, 28.0, 18.0, 0.5)
        self.manager.active_states = {"GRID_01": s1_d1, "GRID_02": s2_d1}
        self.timeline.capture_snapshot(self.d1)

        # Day 2: Delta (GRID_01 updated, GRID_02 removed, GRID_03 added)
        s1_d2 = StateSnapshot("GRID_01", self.dt2, 15.0, 30.0, 20.0, 1.0)
        s3_d2 = StateSnapshot("GRID_03", self.dt2, 8.0, 29.0, 19.0, 0.8)
        self.manager.active_states = {"GRID_01": s1_d2, "GRID_03": s3_d2}
        self.timeline.capture_snapshot(self.d2)

        # Day 3: Delta (GRID_01 updated)
        s1_d3 = StateSnapshot("GRID_01", self.dt3, 15.0, 32.0, 20.0, 1.3)
        s3_d3 = StateSnapshot("GRID_03", self.dt3, 8.0, 29.0, 19.0, 0.8)
        self.manager.active_states = {"GRID_01": s1_d3, "GRID_03": s3_d3}
        self.timeline.capture_snapshot(self.d3)


        # Reconstruct Day 3 state
        reconstructed = self.timeline.reconstruct_state(self.d3)
        reconstruction_map = {s.grid_id: s for s in reconstructed}
        
        self.assertEqual(len(reconstructed), 2)
        self.assertIn("GRID_01", reconstruction_map)
        self.assertIn("GRID_03", reconstruction_map)
        self.assertNotIn("GRID_02", reconstruction_map)
        
        # Verify values applied correctly
        self.assertEqual(reconstruction_map["GRID_01"].rainfall, 15.0)
        self.assertEqual(reconstruction_map["GRID_01"].max_temperature, 32.0)
        self.assertEqual(reconstruction_map["GRID_01"].risk_score, 1.3)
        self.assertEqual(reconstruction_map["GRID_03"].rainfall, 8.0)

    def test_timeline_replay(self):
        """Verify chronological replay of states."""
        s1_d1 = StateSnapshot("GRID_01", self.dt1, 10.0, 30.0, 20.0, 1.0)
        self.manager.active_states = {"GRID_01": s1_d1}
        self.timeline.capture_snapshot(self.d1)
        
        s1_d2 = StateSnapshot("GRID_01", self.dt2, 12.0, 30.0, 20.0, 1.1)
        self.manager.active_states = {"GRID_01": s1_d2}
        self.timeline.capture_snapshot(self.d2)

        replay = self.timeline.replay_timeline(self.d1, self.d2, step_unit="days")
        self.assertEqual(len(replay), 2)
        self.assertEqual(replay[0][0], self.d1)
        self.assertEqual(replay[0][1][0].rainfall, 10.0)
        self.assertEqual(replay[1][0], self.d2)
        self.assertEqual(replay[1][1][0].rainfall, 12.0)

    def test_time_navigation(self):
        """Verify time navigation step bounds and calendar calculations."""
        s1_d1 = StateSnapshot("GRID_01", self.dt1, 10.0, 30.0, 20.0, 1.0)
        self.manager.active_states = {"GRID_01": s1_d1}
        self.timeline.capture_snapshot(self.d1)

        # Create state for a week later (June 8)
        d_week = datetime.date(2026, 6, 8)
        dt_week = datetime.datetime.combine(d_week, datetime.time(12, 0))
        s1_week = StateSnapshot("GRID_01", dt_week, 15.0, 32.0, 20.0, 1.2)
        self.manager.active_states = {"GRID_01": s1_week}
        self.timeline.capture_snapshot(d_week)

        # Navigate 1 week forward from June 1 -> June 8
        target_date, target_state = self.timeline.time_navigation(self.d1, steps=1, unit="weeks")
        self.assertEqual(target_date, datetime.date(2026, 6, 8))
        self.assertEqual(target_state[0].rainfall, 15.0)

        # Navigate 7 days forward from June 1 -> June 8
        target_date_days, target_state_days = self.timeline.time_navigation(self.d1, steps=7, unit="days")
        self.assertEqual(target_date_days, datetime.date(2026, 6, 8))
        self.assertEqual(target_state_days[0].rainfall, 15.0)

    def test_timeline_comparison(self):
        """Verify comparison returns parameter drifts and statistical summaries."""
        # Day 1
        s1_d1 = StateSnapshot("GRID_01", self.dt1, 10.0, 30.0, 20.0, 1.0)
        self.manager.active_states = {"GRID_01": s1_d1}
        self.timeline.capture_snapshot(self.d1)
        
        # Day 2
        s1_d2 = StateSnapshot("GRID_01", self.dt2, 12.0, 33.0, 20.0, 1.5)
        self.manager.active_states = {"GRID_01": s1_d2}
        self.timeline.capture_snapshot(self.d2)

        comparison = self.timeline.compare_timelines(self.d1, self.d2)
        self.assertEqual(comparison["date1"], "2026-06-01")
        self.assertEqual(comparison["date2"], "2026-06-02")
        
        # Verify grid drift calculations
        grid_drift = comparison["drift"]["GRID_01"]
        self.assertEqual(grid_drift["rainfall_change"], 2.0)
        self.assertEqual(grid_drift["temperature_change"], 3.0)
        self.assertEqual(grid_drift["risk_score_change"], 0.5)

        # Verify summary stats
        summary = comparison["summary"]
        self.assertEqual(summary["average_max_temp_change"], 3.0)
        self.assertEqual(summary["average_rainfall_change"], 2.0)
        self.assertEqual(summary["max_temp_increase"]["grid_id"], "GRID_01")
        self.assertEqual(summary["max_temp_increase"]["value"], 3.0)

    def test_aggregated_history_weekly_monthly(self):
        """Verify that daily, weekly, and monthly climate history aggregations compute correctly."""
        # Create a series of snapshots over 8 days (span 2 weeks)
        snapshots = []
        for i in range(8):
            d = self.d1 + datetime.timedelta(days=i)
            dt = datetime.datetime.combine(d, datetime.time(12, 0))
            # Rainfall alternates: 10, 20, 10, 20...
            # Max temperature increases: 30, 31, 32...
            # Risk score: 1.0
            snap = StateSnapshot("GRID_01", dt, 10.0 if i % 2 == 0 else 20.0, 30.0 + i, 20.0, 1.0)
            snapshots.append(snap)
            
            # Save to disk
            self.manager.active_states = {"GRID_01": snap}
            self.timeline.capture_snapshot(d)

        # Setup mock db query
        self.repo.get_historical_state.return_value = snapshots

        # 1. Test weekly aggregates
        # Week 1 (Day 1-7): June 1 to June 7
        # Week 2 (Day 8): June 8 to June 8
        weekly = self.timeline.get_aggregated_history("GRID_01", self.d1, self.d1 + datetime.timedelta(days=7), resolution="weekly")
        self.assertEqual(len(weekly), 2)
        
        # Week 1 Stats:
        # rainfall: 10, 20, 10, 20, 10, 20, 10 -> Total = 100.0
        # max_temp: 30, 31, 32, 33, 34, 35, 36 -> Avg = 33.0
        self.assertEqual(weekly[0]["start_date"], "2026-06-01")
        self.assertEqual(weekly[0]["total_rainfall"], 100.0)
        self.assertEqual(weekly[0]["average_max_temperature"], 33.0)
        self.assertEqual(weekly[0]["record_count"], 7)

        # Week 2 Stats:
        # rainfall: 20.0
        # max_temp: 37.0
        self.assertEqual(weekly[1]["start_date"], "2026-06-08")
        self.assertEqual(weekly[1]["total_rainfall"], 20.0)
        self.assertEqual(weekly[1]["average_max_temperature"], 37.0)
        self.assertEqual(weekly[1]["record_count"], 1)

        # 2. Test monthly aggregates
        # All 8 days fall in June 2026
        monthly = self.timeline.get_aggregated_history("GRID_01", self.d1, self.d1 + datetime.timedelta(days=7), resolution="monthly")
        self.assertEqual(len(monthly), 1)
        self.assertEqual(monthly[0]["year"], 2026)
        self.assertEqual(monthly[0]["month"], 6)
        self.assertEqual(monthly[0]["month_name"], "June")
        self.assertEqual(monthly[0]["record_count"], 8)
        # rainfall total: 10+20+10+20+10+20+10+20 = 120.0
        self.assertEqual(monthly[0]["total_rainfall"], 120.0)
        # avg temp: (30+31+32+33+34+35+36+37)/8 = 33.5
        self.assertEqual(monthly[0]["average_max_temperature"], 33.5)

    def test_database_fallback_query(self):
        """Verify query calls repository first, falling back to local file reconstruction if needed."""
        # 1. DB is active: returns DB list
        db_snap = StateSnapshot("GRID_01", self.dt1, 10.0, 30.0, 20.0, 1.0)
        self.repo.get_historical_state.return_value = [db_snap]
        
        res1 = self.timeline.historical_query("GRID_01", self.d1, self.d1)
        self.assertEqual(len(res1), 1)
        self.assertEqual(res1[0].rainfall, 10.0)
        self.repo.get_historical_state.assert_called_once_with("GRID_01", self.d1, self.d1)

        # 2. DB fails: falls back to file reconstruction
        self.repo.get_historical_state.side_effect = RuntimeError("DB down")
        
        # Save snapshot locally
        s1_d1 = StateSnapshot("GRID_01", self.dt1, 12.5, 30.0, 20.0, 1.0)
        self.manager.active_states = {"GRID_01": s1_d1}
        self.timeline.capture_snapshot(self.d1)

        res2 = self.timeline.historical_query("GRID_01", self.d1, self.d1)
        self.assertEqual(len(res2), 1)
        self.assertEqual(res2[0].rainfall, 12.5) # Loaded from reconstructed file!

if __name__ == "__main__":
    unittest.main()
