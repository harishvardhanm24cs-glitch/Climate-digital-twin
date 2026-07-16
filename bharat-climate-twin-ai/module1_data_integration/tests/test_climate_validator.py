import unittest
from module1_data_integration.backend.acquisition.dataset_metadata import DatasetMetadata
from module1_data_integration.backend.validation.climate_validator import ClimateVariableValidator
from module1_data_integration.backend.validation.validation_registry import ValidationRuleRegistry

class TestClimateVariableValidator(unittest.TestCase):
    def setUp(self):
        self.validator = ClimateVariableValidator()
        self.registry = ValidationRuleRegistry()
        self.sample_meta = DatasetMetadata(
            dataset_id="DS_IMD_RAIN",
            name="IMD Daily Rainfall Grids",
            source="IMD Rainfall",
            file_type="NetCDF",
            coverage="All-India",
            resolution="0.25°",
            file_size_mb=2400.0,
            status="Imported",
            checksum="abc123hash"
        )

    def test_climate_validation_pass(self):
        res = self.validator.validate(self.sample_meta, self.registry.rules)
        self.assertTrue(res["passed"])
        self.assertGreater(res["score"], 90.0)
        self.assertEqual(res["layer"], "Climate Variable Validation")

if __name__ == "__main__":
    unittest.main()
