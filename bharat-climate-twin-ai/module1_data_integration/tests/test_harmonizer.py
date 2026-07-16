import unittest
from module1_data_integration.backend.harmonization.harmonizer import ClimateDatasetHarmonizerEngine

class TestClimateHarmonizer(unittest.TestCase):
    def setUp(self):
        self.harmonizer = ClimateDatasetHarmonizerEngine()

    def test_harmonize_records(self):
        df = self.harmonizer.harmonize_records()
        self.assertIsNotNone(df)
        self.assertIn("observation_id", df.columns)
        self.assertIn("rainfall_mm", df.columns)
        self.assertIn("max_temperature_c", df.columns)
        self.assertEqual(len(df), 4)

if __name__ == "__main__":
    unittest.main()
