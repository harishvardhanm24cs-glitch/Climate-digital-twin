import os
import sys
import datetime
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from climate_twin_core.state_engine.state_snapshot import StateSnapshot
from climate_twin_core.state_engine.state_manager import StateManager
from climate_twin_core.state_engine.state_repository import StateRepository
from climate_twin_core.state_engine.health_monitor import TwinHealthMonitor

NOW = datetime.datetime.now(datetime.timezone.utc)


class TestTwinHealthMonitor(unittest.TestCase):
    def setUp(self):
        self.db_mock = MagicMock()
        self.state_repo = StateRepository(self.db_mock)
        self.state_manager = StateManager(self.state_repo)
        
        # Seed cache states
        self.states = [
            StateSnapshot("TN_0800_7600", NOW, 15.0, 33.0, 24.0, 1.0, "CURRENT"),
            StateSnapshot("TN_1100_7800", NOW, 0.0, 39.0, 27.0, 2.0, "WARNING"),
        ]
        self.state_manager.active_states = {s.grid_id: s for s in self.states}
        
        self.monitor = TwinHealthMonitor()

    def test_get_system_memory(self):
        metrics = self.monitor.get_system_memory()
        self.assertIn("host_total_gb", metrics)
        self.assertIn("host_percent_used", metrics)
        self.assertGreater(metrics["host_total_gb"], 0.0)

    def test_get_process_rss(self):
        rss = self.monitor.get_process_rss()
        self.assertGreater(rss, 0.0)

    def test_check_state_engine_health(self):
        metrics = self.monitor.check_state_engine_health(self.state_manager)
        self.assertEqual(metrics["active_grids_count"], 2)
        self.assertEqual(metrics["validation_status"], "OK")
        self.assertIn("CURRENT", metrics["status_distribution"])
        self.assertIn("WARNING", metrics["status_distribution"])
        self.assertGreater(metrics["cache_memory_bytes"], 0)

    def test_check_database_health_success(self):
        # Setup mock db query return values
        self.db_mock.execute.return_value.scalar.return_value = 1
        # Mock index rows return value
        self.db_mock.execute.return_value.fetchall.return_value = [("climate_grid_geom_gist",)]
        
        res = self.monitor.check_database_health(self.db_mock)
        self.assertTrue(res["connection_ok"])

    def test_check_pipeline_health(self):
        res = self.monitor.check_pipeline_health(self.db_mock)
        self.assertIn("last_run_status", res)

    def test_generate_prometheus_metrics(self):
        mock_report = {
            "status": "HEALTHY",
            "database": {
                "connection_ok": True,
                "postgis_enabled": True,
                "tables_exist_ok": True,
                "spatial_index_ok": True,
                "total_records": 128,
                "query_latency_ms": 1.25,
                "geometry_audit_ok": True
            },
            "pipeline": {
                "last_run_status": "SUCCESS",
                "records_processed": 128,
                "records_inserted": 128
            },
            "synchronization": {
                "total_runs": 45,
                "success_rate_percent": 100.0,
                "total_grids_added": 12,
                "total_grids_updated": 32
            },
            "state_engine": {
                "active_grids_count": 2,
                "cache_memory_bytes": 450
            },
            "memory": {
                "host_total_gb": 16.0,
                "host_used_gb": 8.0,
                "host_percent_used": 50.0,
                "process_rss_mb": 120.0
            },
            "performance": {
                "state_refresh_avg_ms": 0.8,
                "tile_rendering_avg_ms": 35.0,
                "scenario_simulation_avg_ms": 12.0,
                "event_detection_avg_ms": 5.0
            }
        }
        
        prom_text = self.monitor.generate_prometheus_metrics(mock_report)
        self.assertIn("twin_status 1", prom_text)
        self.assertIn("twin_database_connection_status 1", prom_text)
        self.assertIn("twin_state_active_grids_total 2", prom_text)
        self.assertIn("twin_memory_host_percent 50.0", prom_text)


if __name__ == "__main__":
    unittest.main()
