import unittest
from module1_data_integration.backend.repository.repository_manager import NationalClimateRepositoryManager

class TestNationalRepository(unittest.TestCase):
    def setUp(self):
        self.manager = NationalClimateRepositoryManager()

    def test_repository_pipeline_execution(self):
        reports = self.manager.run_repository_pipeline()
        self.assertIn("health_report", reports)
        self.assertIn("stats_report", reports)

if __name__ == "__main__":
    unittest.main()
