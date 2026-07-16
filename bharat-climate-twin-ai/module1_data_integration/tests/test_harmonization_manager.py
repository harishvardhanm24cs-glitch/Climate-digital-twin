import unittest
import os
from module1_data_integration.backend.harmonization.harmonization_manager import ClimateDatasetHarmonizationManager

class TestHarmonizationManager(unittest.TestCase):
    def setUp(self):
        self.manager = ClimateDatasetHarmonizationManager()

    def test_run_harmonization_pipeline(self):
        deliverables = self.manager.run_harmonization_pipeline()
        self.assertTrue(os.path.exists(deliverables["csv"]))
        self.assertTrue(os.path.exists(deliverables["report_json"]))
        self.assertTrue(os.path.exists(deliverables["schema_json"]))

if __name__ == "__main__":
    unittest.main()
