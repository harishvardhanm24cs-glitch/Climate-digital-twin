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
from climate_twin_core.state_engine.simulation_engine import ScenarioSimulationEngine

class TestScenarioSimulationEngine(unittest.TestCase):
    def setUp(self):
        # Create temp files for simulation history and results
        self.temp_dir = tempfile.mkdtemp()
        self.sim_dir = os.path.join(self.temp_dir, "simulations")
        self.result_path = os.path.join(self.temp_dir, "simulation_result.json")

        # Mock repository
        self.mock_db = MagicMock()
        self.repo = MagicMock(spec=StateRepository)
        self.repo.db = self.mock_db
        
        self.manager = StateManager(self.repo)
        self.engine = ScenarioSimulationEngine(
            self.manager, history_dir=self.sim_dir, result_path=self.result_path
        )

        self.test_date = datetime.date(2026, 6, 25)
        self.test_datetime = datetime.datetime(2026, 6, 25, 12, 0, 0)

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_invalid_scenario_type(self):
        """Verify engine rejects unsupported scenario types."""
        with self.assertRaises(ValueError):
            self.engine.run_simulation(self.test_date, "invalid_scenario", 2.0)

    def test_simulation_no_active_snapshots(self):
        """Verify engine raises error if no states are loaded in the state manager."""
        with self.assertRaises(ValueError):
            self.engine.run_simulation(self.test_date, "temperature_increase", 2.0)

    def test_temperature_increase_scenario(self):
        """Verify temperature increase offsets temperatures, adds risk, and evaluates warnings."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0)
        self.manager.active_states = {"GRID_01": snap}

        # Run temperature increase of 6.0C (should increase temp to 41.0C and trigger WARNING status)
        result = self.engine.run_simulation(self.test_date, "temperature_increase", 6.0)

        # Original state manager active state should be untouched
        self.assertEqual(self.manager.active_states["GRID_01"].max_temperature, 35.0)

        # Check simulated results
        self.assertEqual(len(result["grids"]), 1)
        sim_grid = result["grids"][0]
        self.assertEqual(sim_grid["grid_id"], "GRID_01")
        self.assertEqual(sim_grid["max_temperature"], 41.0)
        self.assertEqual(sim_grid["min_temperature"], 31.0)
        # Risk score: 1.0 + 0.2 * 6.0 = 2.2
        self.assertEqual(sim_grid["risk_score"], 2.2)
        # Temp >= 40.0 triggers WARNING
        self.assertEqual(sim_grid["status"], "WARNING")

        # Verify summary stats
        self.assertEqual(result["summary"]["average_max_temperature_before"], 35.0)
        self.assertEqual(result["summary"]["average_max_temperature_after"], 41.0)
        self.assertEqual(result["summary"]["average_risk_score_after"], 2.2)
        self.assertEqual(result["summary"]["transitions"]["normal_to_warning"], 1)

    def test_rainfall_increase_scenario(self):
        """Verify rainfall increase scales rainfall and triggers warning score changes."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 100.0, 35.0, 25.0, 1.0)
        self.manager.active_states = {"GRID_01": snap}

        # Scale rainfall by +60% (100.0 * 1.6 = 160.0, triggers extreme rainfall flood risk)
        result = self.engine.run_simulation(self.test_date, "rainfall_increase", 60.0)
        sim_grid = result["grids"][0]
        
        self.assertEqual(sim_grid["rainfall"], 160.0)
        # Risk: 1.0 + 1.5 (due to rain >= 150.0) = 2.5
        self.assertEqual(sim_grid["risk_score"], 2.5)
        # Rain >= 150.0 triggers WARNING
        self.assertEqual(sim_grid["status"], "WARNING")

    def test_rainfall_decrease_scenario(self):
        """Verify rainfall decrease scales rainfall down with 0.0 floor."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 8.0, 35.0, 25.0, 1.0)
        self.manager.active_states = {"GRID_01": snap}

        # Scale rainfall down by -90% (8.0 * 0.1 = 0.8, triggers low rainfall dry risk)
        result = self.engine.run_simulation(self.test_date, "rainfall_decrease", 90.0)
        sim_grid = result["grids"][0]
        
        self.assertEqual(sim_grid["rainfall"], 0.8)
        # Risk: 1.0 + 1.0 (due to rain < 5.0) = 2.0
        self.assertEqual(sim_grid["risk_score"], 2.0)
        self.assertEqual(sim_grid["status"], "WARNING")

        # Scale down by 150% (should clamp to 0.0 floor)
        result_clamped = self.engine.run_simulation(self.test_date, "rainfall_decrease", 150.0)
        self.assertEqual(result_clamped["grids"][0]["rainfall"], 0.0)

    def test_heatwave_scenario(self):
        """Verify heatwave increases temperature and triggers critical status."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 10.0, 38.0, 25.0, 1.0)
        self.manager.active_states = {"GRID_01": snap}

        # Heatwave with +8.0C offset (38.0 + 8.0 = 46.0C, triggers CRITICAL temp)
        result = self.engine.run_simulation(self.test_date, "heatwave", 8.0)
        sim_grid = result["grids"][0]

        self.assertEqual(sim_grid["max_temperature"], 46.0)
        # Temp >= 45.0 triggers CRITICAL
        self.assertEqual(sim_grid["status"], "CRITICAL")
        self.assertEqual(result["summary"]["transitions"]["normal_to_critical"], 1)

    def test_drought_scenario(self):
        """Verify drought zeros rainfall and applies heavy risk score penalty."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 25.0, 35.0, 25.0, 1.0)
        self.manager.active_states = {"GRID_01": snap}

        result = self.engine.run_simulation(self.test_date, "drought", 0.0)
        sim_grid = result["grids"][0]

        self.assertEqual(sim_grid["rainfall"], 0.0)
        # Risk: 1.0 + 2.0 (drought penalty) = 3.0
        self.assertEqual(sim_grid["risk_score"], 3.0)
        self.assertEqual(sim_grid["status"], "WARNING")

    def test_export_and_history_logging(self):
        """Verify that simulation outputs write correctly to result and history files."""
        snap = StateSnapshot("GRID_01", self.test_datetime, 10.0, 35.0, 25.0, 1.0)
        self.manager.active_states = {"GRID_01": snap}

        # Run simulation
        result = self.engine.run_simulation(self.test_date, "temperature_increase", 2.0, name="HeatTest")
        sim_id = result["simulation_id"]

        # Check latest result file is generated
        self.assertTrue(os.path.exists(self.result_path))
        with open(self.result_path, "r", encoding="utf-8") as f:
            res_data = json.load(f)
        self.assertEqual(res_data["simulation_id"], sim_id)
        self.assertEqual(res_data["name"], "HeatTest")

        # Check history log file exists
        history_file = os.path.join(self.sim_dir, f"simulation_2026-06-25_{sim_id}.json")
        self.assertTrue(os.path.exists(history_file))

        # Check history list retrieval
        history_list = self.engine.get_simulation_history()
        self.assertEqual(len(history_list), 1)
        self.assertEqual(history_list[0]["simulation_id"], sim_id)
        self.assertEqual(history_list[0]["name"], "HeatTest")

if __name__ == "__main__":
    unittest.main()
