import sys
import os
import datetime
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.change_detector import ChangeDetector, ChangeSet
from climate_twin_core.state_engine.synchronization_history import SynchronizationHistory, SyncRecord
from climate_twin_core.state_engine.sync_manager import SyncManager

NOW = datetime.datetime.now(datetime.timezone.utc)


# ─────────────────────────────────────────────
# ChangeDetector tests
# ─────────────────────────────────────────────
class TestChangeDetector(unittest.TestCase):
    def setUp(self):
        self.detector = ChangeDetector()
        self.current = {
            "TN_0800_7600": StateSnapshot("TN_0800_7600", NOW, 14.5, 33.8, 23.5, 0.8, "CURRENT"),
            "TN_0825_7625": StateSnapshot("TN_0825_7625", NOW, 21.4, 34.2, 25.0, 1.2, "CURRENT"),
        }

    def test_detects_addition(self):
        incoming = {
            **self.current,
            "TN_NEW_GRID": StateSnapshot("TN_NEW_GRID", NOW, 5.0, 30.0, 22.0, 0.5, "CURRENT"),
        }
        cs = self.detector.detect(self.current, incoming)
        self.assertEqual(len(cs.added), 1)
        self.assertEqual(cs.added[0].grid_id, "TN_NEW_GRID")

    def test_detects_update(self):
        changed = dict(self.current)
        changed["TN_0800_7600"] = StateSnapshot("TN_0800_7600", NOW, 99.9, 33.8, 23.5, 0.8, "CURRENT")
        cs = self.detector.detect(self.current, changed)
        self.assertEqual(len(cs.updated), 1)
        self.assertEqual(cs.updated[0][0].grid_id, "TN_0800_7600")

    def test_detects_removal(self):
        incoming = {"TN_0800_7600": self.current["TN_0800_7600"]}
        cs = self.detector.detect(self.current, incoming)
        self.assertEqual(len(cs.removed), 1)

    def test_detects_unchanged(self):
        cs = self.detector.detect(self.current, dict(self.current))
        self.assertEqual(len(cs.unchanged), 2)
        self.assertFalse(cs.has_changes)

    def test_has_changes_true_on_update(self):
        changed = dict(self.current)
        changed["TN_0800_7600"] = StateSnapshot("TN_0800_7600", NOW, 50.0, 33.8, 23.5, 0.8, "WARNING")
        cs = self.detector.detect(self.current, changed)
        self.assertTrue(cs.has_changes)


# ─────────────────────────────────────────────
# SynchronizationHistory tests
# ─────────────────────────────────────────────
class TestSynchronizationHistory(unittest.TestCase):
    def setUp(self):
        self.history = SynchronizationHistory("logs/test_sync_history")
        self.rec = SyncRecord(
            sync_id="test001",
            timestamp=NOW.isoformat().replace("+00:00", "Z"),
            date=NOW.date().isoformat(),
            status="SUCCESS",
            added=1,
            updated=2,
            unchanged=2,
            removed=0,
            duration_seconds=0.0008,
            added_grids=["TN_NEW_GRID"],
            updated_grids=["TN_0800_7600", "TN_1100_7800"]
        )

    def test_record_persists(self):
        path = self.history.record(self.rec)
        self.assertTrue(os.path.exists(path))

    def test_load_all_returns_records(self):
        self.history.record(self.rec)
        records = self.history.load_all()
        self.assertGreater(len(records), 0)

    def test_last_returns_most_recent(self):
        self.history.record(self.rec)
        last = self.history.last()
        self.assertIsNotNone(last)
        self.assertEqual(last.sync_id, "test001")

    def test_summary_aggregates_correctly(self):
        self.history.record(self.rec)
        summary = self.history.summary()
        self.assertGreater(summary["total_runs"], 0)
        self.assertIn("success_rate_pct", summary)


# ─────────────────────────────────────────────
# SyncManager tests
# ─────────────────────────────────────────────
class TestSyncManager(unittest.TestCase):
    def setUp(self):
        self.manager = SyncManager()

    def test_synchronize_returns_record(self):
        rec = self.manager.synchronize()
        self.assertEqual(rec["status"], "SUCCESS")
        self.assertIn("sync_id", rec)

    def test_synchronize_detects_additions(self):
        rec = self.manager.synchronize()
        self.assertGreater(rec["added"], 0)

    def test_synchronize_detects_updates(self):
        rec = self.manager.synchronize()
        self.assertGreater(rec["updated"], 0)

    def test_synchronize_version_incremented(self):
        self.manager.synchronize()
        self.assertEqual(self.manager._active_states["TN_0800_7600"].version, 2)

    def test_sync_report_exported(self):
        self.manager.synchronize()
        self.assertTrue(os.path.exists(os.path.join("reports", "sync_report.json")))


if __name__ == "__main__":
    unittest.main()
