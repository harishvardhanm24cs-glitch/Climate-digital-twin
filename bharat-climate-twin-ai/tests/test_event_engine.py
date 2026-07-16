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
from climate_twin_core.state_engine.event_engine import ClimateEvent, ClimateEventEngine

class TestClimateEventEngine(unittest.TestCase):
    def setUp(self):
        # Create temp dir for event history logs
        self.temp_dir = tempfile.mkdtemp()
        self.event_dir = os.path.join(self.temp_dir, "events")

        # Mock repository
        self.mock_db = MagicMock()
        self.repo = MagicMock(spec=StateRepository)
        self.repo.db = self.mock_db
        
        self.manager = StateManager(self.repo)
        self.engine = ClimateEventEngine(self.manager, history_dir=self.event_dir)

        self.test_date = datetime.date(2026, 6, 25)
        self.test_datetime = datetime.datetime(2026, 6, 25, 12, 0, 0)

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_heavy_rainfall_detection(self):
        """Verify heavy rainfall triggers alerts with correct severity and confidence."""
        # 1. Normal rainfall (no event)
        snap1 = StateSnapshot("GRID_01", self.test_datetime, 50.0, 32.0, 24.0, 1.0)
        # 2. Warning level (100.0 <= rain < 150.0)
        snap2 = StateSnapshot("GRID_02", self.test_datetime, 120.0, 32.0, 24.0, 1.5)
        # 3. Critical level (rain >= 150.0)
        snap3 = StateSnapshot("GRID_03", self.test_datetime, 160.0, 32.0, 24.0, 2.5)

        self.manager.active_states = {
            "GRID_01": snap1,
            "GRID_02": snap2,
            "GRID_03": snap3
        }

        events = self.engine.detect_events(self.test_date)
        # Rain events: GRID_02 (heavy_rainfall, warning), GRID_03 (heavy_rainfall, critical, flood_risk, critical)
        # Wait, let's filter specifically for heavy_rainfall events
        rain_events = [e for e in events if e.event_type == "heavy_rainfall"]
        self.assertEqual(len(rain_events), 2)

        e_warn = next(e for e in rain_events if e.grid_id == "GRID_02")
        e_crit = next(e for e in rain_events if e.grid_id == "GRID_03")

        self.assertEqual(e_warn.severity, "WARNING")
        self.assertAlmostEqual(e_warn.confidence, 0.85, places=2)
        self.assertIn("120", e_warn.description)

        self.assertEqual(e_crit.severity, "CRITICAL")
        self.assertAlmostEqual(e_crit.confidence, 1.0, places=2) # 0.75 + (160 - 100)/200 = 1.05 clamped to 1.0

    def test_heatwave_detection(self):
        """Verify heatwave temperature triggers alerts with correct severity and confidence."""
        # 1. Normal temp (no event)
        snap1 = StateSnapshot("GRID_01", self.test_datetime, 10.0, 38.0, 24.0, 1.0)
        # 2. Warning level (40.0 <= temp < 45.0)
        snap2 = StateSnapshot("GRID_02", self.test_datetime, 10.0, 42.0, 24.0, 1.5)
        # 3. Critical level (temp >= 45.0)
        snap3 = StateSnapshot("GRID_03", self.test_datetime, 10.0, 46.0, 24.0, 2.5)

        self.manager.active_states = {
            "GRID_01": snap1,
            "GRID_02": snap2,
            "GRID_03": snap3
        }

        events = self.engine.detect_events(self.test_date)
        heat_events = [e for e in events if e.event_type == "heatwave"]
        self.assertEqual(len(heat_events), 2)

        e_warn = next(e for e in heat_events if e.grid_id == "GRID_02")
        e_crit = next(e for e in heat_events if e.grid_id == "GRID_03")

        self.assertEqual(e_warn.severity, "WARNING")
        self.assertAlmostEqual(e_warn.confidence, 0.88, places=2) # 0.8 + 2.0/25.0 = 0.88

        self.assertEqual(e_crit.severity, "CRITICAL")
        self.assertAlmostEqual(e_crit.confidence, 1.0, places=2) # 0.8 + 6.0/25.0 = 1.04 clamped to 1.0

    def test_drought_detection(self):
        """Verify drought conditions trigger alerts under low rainfall + high risk thresholds."""
        # 1. Low rainfall but low risk (no event)
        snap1 = StateSnapshot("GRID_01", self.test_datetime, 4.0, 35.0, 24.0, 1.0)
        # 2. Warning level (rainfall < 5.0 and risk >= 2.0)
        snap2 = StateSnapshot("GRID_02", self.test_datetime, 3.0, 35.0, 24.0, 2.5)
        # 3. Critical level (rainfall < 1.0 and risk >= 4.0)
        snap3 = StateSnapshot("GRID_03", self.test_datetime, 0.5, 35.0, 24.0, 4.2)

        self.manager.active_states = {
            "GRID_01": snap1,
            "GRID_02": snap2,
            "GRID_03": snap3
        }

        events = self.engine.detect_events(self.test_date)
        drought_events = [e for e in events if e.event_type == "drought"]
        self.assertEqual(len(drought_events), 2)

        e_warn = next(e for e in drought_events if e.grid_id == "GRID_02")
        e_crit = next(e for e in drought_events if e.grid_id == "GRID_03")

        self.assertEqual(e_warn.severity, "WARNING")
        self.assertAlmostEqual(e_warn.confidence, 0.80, places=2) # 0.65 + 0.06 * 2.5 = 0.80

        self.assertEqual(e_crit.severity, "CRITICAL")
        self.assertAlmostEqual(e_crit.confidence, 0.902, places=2) # 0.65 + 0.06 * 4.2 = 0.902

    def test_flood_risk_detection(self):
        """Verify flood risk triggers on extreme rainfall or heavy rainfall with risk correlation."""
        # 1. Heavy rainfall (100mm) but low risk (no flood event, just rainfall event)
        snap1 = StateSnapshot("GRID_01", self.test_datetime, 100.0, 32.0, 24.0, 1.0)
        # 2. Heavy rainfall (100mm) with risk >= 3.0 (WARNING flood event)
        snap2 = StateSnapshot("GRID_02", self.test_datetime, 110.0, 32.0, 24.0, 3.2)
        # 3. Extreme rainfall (>=120.0mm) (WARNING flood event)
        snap3 = StateSnapshot("GRID_03", self.test_datetime, 130.0, 32.0, 24.0, 2.5)
        # 4. Extreme rainfall (>=150.0mm) (CRITICAL flood event)
        snap4 = StateSnapshot("GRID_04", self.test_datetime, 160.0, 32.0, 24.0, 2.5)

        self.manager.active_states = {
            "GRID_01": snap1,
            "GRID_02": snap2,
            "GRID_03": snap3,
            "GRID_04": snap4
        }

        events = self.engine.detect_events(self.test_date)
        flood_events = [e for e in events if e.event_type == "flood_risk"]
        self.assertEqual(len(flood_events), 3)

        self.assertIn("GRID_02", [e.grid_id for e in flood_events])
        self.assertIn("GRID_03", [e.grid_id for e in flood_events])
        self.assertIn("GRID_04", [e.grid_id for e in flood_events])

        e_crit = next(e for e in flood_events if e.grid_id == "GRID_04")
        self.assertEqual(e_crit.severity, "CRITICAL")
        self.assertAlmostEqual(e_crit.confidence, 0.825, places=2) # 0.7 + 0.05 * 2.5 = 0.825

    def test_event_history_exports(self):
        """Verify detected events are written to logs and read back correctly."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 160.0, 46.0, 24.0, 4.5)
        self.manager.active_states = {"GRID_01": snap}

        events = self.engine.detect_events(self.test_date)
        self.assertTrue(len(events) > 0)

        # Save history
        file_path = self.engine.store_event_history(self.test_date, events)
        self.assertTrue(os.path.exists(file_path))

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["total_events"], len(events))
        self.assertEqual(data["date"], "2026-06-25")

        # Read history list
        history = self.engine.get_event_history()
        self.assertEqual(len(history), len(events))
        self.assertEqual(history[0]["grid_id"], "GRID_01")
        self.assertEqual(history[0]["status"], "ACTIVE")

if __name__ == "__main__":
    unittest.main()
