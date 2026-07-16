import unittest
from module1_data_integration.backend.validation.validation_manager import ClimateDatasetValidationManager

class TestValidationManager(unittest.TestCase):
    def setUp(self):
        self.manager = ClimateDatasetValidationManager()

    def test_full_validation_pipeline(self):
        results = self.manager.validate_all_acquired_datasets()
        self.assertIn("DS_IMD_RAIN", results)
        self.assertEqual(results["DS_IMD_RAIN"]["gate_status"], "PASS")
        self.assertGreater(results["DS_IMD_RAIN"]["overall_quality_score"], 80.0)

if __name__ == "__main__":
    unittest.main()
