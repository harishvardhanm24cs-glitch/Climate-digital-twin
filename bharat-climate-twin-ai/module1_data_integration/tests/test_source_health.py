import unittest
from module1_data_integration.backend.config import DataSourceConfig
from module1_data_integration.backend.source_manager import NationalClimateDataSourceManager

class TestSourceHealthMonitoring(unittest.TestCase):
    def setUp(self):
        self.config = DataSourceConfig()
        self.manager = NationalClimateDataSourceManager(self.config)

    def test_health_check_execution(self):
        report = self.manager.run_health_checks()
        self.assertTrue(report["overall_health_passed"])
        self.assertEqual(report["checked_sources_count"], 5)
        self.assertIn("IMD", report["sources_health"])
        self.assertTrue(report["sources_health"]["IMD"]["healthy"])

if __name__ == "__main__":
    unittest.main()
