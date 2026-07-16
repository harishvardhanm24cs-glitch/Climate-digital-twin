import os
import sys
import json
import unittest
import shutil
import tempfile
import datetime
import time
from unittest.mock import MagicMock, patch

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_serializer import StateSerializer
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.sync_engine import StateSyncEngine, StateDiff
from climate_twin_core.state_engine.sync_monitor import SyncMonitor
from climate_twin_core.state_engine.sync_scheduler import SyncScheduler

class TestStateSynchronizationEngine(unittest.TestCase):
    def setUp(self):
        # Create temp dir for sync logs and archives
        self.temp_dir = tempfile.mkdtemp()
        self.log_dir = os.path.join(self.temp_dir, "sync_logs")
        self.monitor = SyncMonitor(log_dir=self.log_dir)

        # Mock repository
        self.mock_db = MagicMock()
        self.repo = MagicMock(spec=StateRepository)
        self.repo.db = self.mock_db
        
        self.manager = StateManager(self.repo)
        self.engine = StateSyncEngine(self.manager, self.repo, self.monitor)
        self.scheduler = SyncScheduler(self.engine)

        self.test_date = datetime.date(2026, 6, 25)
        self.test_datetime = datetime.datetime(2026, 6, 25, 12, 0, 0)

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_change_detection_and_diff(self):
        """Verify StateDiff identifies additions, removals, updates, and unchanged states."""
        # 1. Twin active states
        twin_snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0, version=2) # unchanged
        twin_snap2 = StateSnapshot("GRID_02", self.test_datetime, 15.0, 36.0, 26.0, 1.2, version=2) # updated
        twin_snap3 = StateSnapshot("GRID_03", self.test_datetime, 5.0, 32.0, 24.0, 0.8, version=1)  # removed (in twin, not db)
        
        self.manager.active_states = {
            "GRID_01": twin_snap1,
            "GRID_02": twin_snap2,
            "GRID_03": twin_snap3
        }

        # 2. DB states
        db_snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0) # matches twin_snap1
        db_snap2 = StateSnapshot("GRID_02", self.test_datetime, 20.0, 36.0, 26.0, 1.5) # differs from twin_snap2
        db_snap4 = StateSnapshot("GRID_04", self.test_datetime, 8.0, 30.0, 22.0, 1.1)  # added (in db, not twin)

        self.repo.get_latest_state.return_value = [db_snap1, db_snap2, db_snap4]

        # Detect changes
        diff = self.engine.detect_changes(self.test_date)
        
        self.assertTrue(diff.has_changes())
        
        # Verify added (exists in DB, missing in Twin)
        self.assertEqual(len(diff.added), 1)
        self.assertEqual(diff.added[0].grid_id, "GRID_04")
        
        # Verify removed (exists in Twin, missing in DB)
        self.assertEqual(len(diff.removed), 1)
        self.assertEqual(diff.removed[0].grid_id, "GRID_03")
        
        # Verify updated (both exist but values differ)
        self.assertEqual(len(diff.updated), 1)
        self.assertEqual(diff.updated[0][0].grid_id, "GRID_02")
        self.assertEqual(diff.updated[0][1].rainfall, 20.0) # db snapshot rainfall is 20.0
        
        # Verify unchanged (both exist and match)
        self.assertEqual(len(diff.unchanged), 1)
        self.assertEqual(diff.unchanged[0].grid_id, "GRID_01")

    def test_conflict_resolution_strategies(self):
        """Verify db_wins and twin_wins strategies produce correct updates."""
        twin_snap = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0, version=2)
        db_snap = StateSnapshot("GRID_01", self.test_datetime, 15.0, 36.0, 25.0, 1.5)

        # 1. db_wins: twin snap gets updated to DB values and version increments to 3
        resolved_db_wins = self.engine.resolve_conflict(twin_snap, db_snap, "db_wins")
        self.assertEqual(resolved_db_wins.rainfall, 15.0)
        self.assertEqual(resolved_db_wins.max_temperature, 36.0)
        self.assertEqual(resolved_db_wins.version, 3)

        # 2. twin_wins: twin snap is kept as is (will be written back to DB)
        resolved_twin_wins = self.engine.resolve_conflict(twin_snap, db_snap, "twin_wins")
        self.assertEqual(resolved_twin_wins.rainfall, 10.0)
        self.assertEqual(resolved_twin_wins.version, 2)

    def test_apply_incremental_update_db_wins(self):
        """Verify database-wins incremental sync correctly modifies active states and logs."""
        twin_snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0, version=2)
        twin_snap3 = StateSnapshot("GRID_03", self.test_datetime, 5.0, 32.0, 24.0, 0.8, version=1)
        
        self.manager.active_states = {
            "GRID_01": twin_snap1,
            "GRID_03": twin_snap3
        }

        db_snap1 = StateSnapshot("GRID_01", self.test_datetime, 15.0, 35.0, 25.0, 1.0) # updated
        db_snap4 = StateSnapshot("GRID_04", self.test_datetime, 8.0, 30.0, 22.0, 1.1)  # added

        self.repo.get_latest_state.return_value = [db_snap1, db_snap4]

        # Apply update
        result = self.engine.apply_incremental_update(self.test_date, conflict_strategy="db_wins")
        
        # Verify active state modifications
        # GRID_01 updated with db values (version 3)
        self.assertEqual(self.manager.active_states["GRID_01"].rainfall, 15.0)
        self.assertEqual(self.manager.active_states["GRID_01"].version, 3)
        # GRID_03 removed (missing in DB)
        self.assertNotIn("GRID_03", self.manager.active_states)
        # GRID_04 added (version 1)
        self.assertIn("GRID_04", self.manager.active_states)
        self.assertEqual(self.manager.active_states["GRID_04"].version, 1)

        # Verify logs
        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["counts"]["added"], 1)
        self.assertEqual(result["counts"]["removed"], 1)
        self.assertEqual(result["counts"]["updated"], 1)

        history = self.monitor.get_sync_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["sync_id"], result["sync_id"])
        
        # Check pre-sync backup file exists
        pre_sync_file = os.path.join(self.log_dir, f"pre_sync_{result['sync_id']}.json")
        self.assertTrue(os.path.exists(pre_sync_file))

    def test_apply_incremental_update_twin_wins(self):
        """Verify twin-wins incremental sync writes twin values to database repository."""
        twin_snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0, version=2)
        self.manager.active_states = {"GRID_01": twin_snap1}

        db_snap1 = StateSnapshot("GRID_01", self.test_datetime, 15.0, 35.0, 25.0, 1.0) # updated
        self.repo.get_latest_state.return_value = [db_snap1]

        # Apply update
        result = self.engine.apply_incremental_update(self.test_date, conflict_strategy="twin_wins")

        # Verify DB write was invoked
        self.repo.save_state.assert_called_once()
        saved_snap = self.repo.save_state.call_args[0][0]
        self.assertEqual(saved_snap.grid_id, "GRID_01")
        self.assertEqual(saved_snap.rainfall, 10.0) # twin wins, so rainfall is 10.0

        # Twin state should remain at version 2
        self.assertEqual(self.manager.active_states["GRID_01"].version, 2)
        self.assertEqual(self.manager.active_states["GRID_01"].rainfall, 10.0)

    def test_rollback_db_wins(self):
        """Verify rollback restores manager active states to pre-sync state."""
        twin_snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0, version=2)
        twin_snap3 = StateSnapshot("GRID_03", self.test_datetime, 5.0, 32.0, 24.0, 0.8, version=1)
        
        self.manager.active_states = {
            "GRID_01": twin_snap1,
            "GRID_03": twin_snap3
        }

        db_snap1 = StateSnapshot("GRID_01", self.test_datetime, 15.0, 35.0, 25.0, 1.0) # updated
        db_snap4 = StateSnapshot("GRID_04", self.test_datetime, 8.0, 30.0, 22.0, 1.1)  # added

        self.repo.get_latest_state.return_value = [db_snap1, db_snap4]

        # Sync
        result = self.engine.apply_incremental_update(self.test_date, conflict_strategy="db_wins")
        sync_id = result["sync_id"]
        
        # Verify sync changed state
        self.assertNotIn("GRID_03", self.manager.active_states)
        self.assertIn("GRID_04", self.manager.active_states)
        self.assertEqual(self.manager.active_states["GRID_01"].rainfall, 15.0)

        # Rollback
        rollback_success = self.engine.rollback(sync_id)
        self.assertTrue(rollback_success)

        # Verify state is restored
        self.assertIn("GRID_03", self.manager.active_states)
        self.assertNotIn("GRID_04", self.manager.active_states)
        self.assertEqual(self.manager.active_states["GRID_01"].rainfall, 10.0)
        self.assertEqual(self.manager.active_states["GRID_01"].version, 2)

    def test_rollback_twin_wins(self):
        """Verify rollback reverts database writes when twin_wins was used."""
        twin_snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0, version=2)
        self.manager.active_states = {"GRID_01": twin_snap1}

        db_snap1 = StateSnapshot("GRID_01", self.test_datetime, 15.0, 35.0, 25.0, 1.0) # updated
        self.repo.get_latest_state.return_value = [db_snap1]

        # Sync with twin_wins
        result = self.engine.apply_incremental_update(self.test_date, conflict_strategy="twin_wins")
        sync_id = result["sync_id"]
        
        # Reset mock calls before rollback
        self.repo.save_state.reset_mock()

        # Rollback
        rollback_success = self.engine.rollback(sync_id)
        self.assertTrue(rollback_success)

        # Verify DB rollback saved old DB value back
        self.repo.save_state.assert_called_once()
        reverted_snap = self.repo.save_state.call_args[0][0]
        self.assertEqual(reverted_snap.grid_id, "GRID_01")
        self.assertEqual(reverted_snap.rainfall, 15.0) # original DB rainfall was 15.0

    def test_scheduler_methods(self):
        """Verify SyncScheduler runner and configuration methods."""
        # 1. Test run_once
        self.engine.apply_incremental_update = MagicMock(return_value={"status": "SUCCESS"})
        result = self.scheduler.run_once(self.test_date, conflict_strategy="twin_wins")
        self.engine.apply_incremental_update.assert_called_once_with(self.test_date, "twin_wins")
        self.assertEqual(result["status"], "SUCCESS")

        # 2. Test schedule_hourly_sync
        self.scheduler.schedule_hourly_sync(self.test_date, conflict_strategy="db_wins")
        self.assertTrue(self.scheduler.hourly_scheduled)
        self.assertEqual(self.scheduler.conflict_strategy, "db_wins")
        self.assertEqual(self.scheduler.target_date, self.test_date)

    def test_scheduler_background_thread(self):
        """Verify SyncScheduler can start and stop its background loop."""
        self.engine.apply_incremental_update = MagicMock(return_value={"status": "SUCCESS"})
        
        # Configure hourly sync
        self.scheduler.schedule_hourly_sync(self.test_date)
        
        # Start with a very short interval for validation (0.1s)
        self.scheduler.start(interval_seconds=0.1)
        self.assertTrue(self.scheduler._thread.is_alive())
        
        # Let it run for a bit
        time.sleep(0.35)
        
        # Stop
        self.scheduler.stop()
        self.assertFalse(self.scheduler._thread.is_alive())
        self.assertTrue(self.engine.apply_incremental_update.call_count >= 1)

if __name__ == "__main__":
    unittest.main()
