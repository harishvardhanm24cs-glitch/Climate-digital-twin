import unittest
from module1_data_integration.backend.acquisition.dataset_detector import DatasetDetectorEngine
from module1_data_integration.backend.acquisition.dataset_manager import ClimateDatasetAcquisitionManager

class TestDatasetDetector(unittest.TestCase):
    def setUp(self):
        self.detector = DatasetDetectorEngine()
        self.manager = ClimateDatasetAcquisitionManager()

    def test_netcdf_detection(self):
        info = self.detector.detect_format_and_structure("rainfall_2024.nc", "IMD Rainfall")
        self.assertEqual(info["file_type"], "NetCDF")
        self.assertIn("rain", info["variables"])
        self.assertIn("time", info["dimensions"])

    def test_registered_acquisition_datasets(self):
        catalog = self.manager.registry.get_all_datasets()
        self.assertIn("DS_IMD_RAIN", catalog)
        self.assertEqual(catalog["DS_IMD_RAIN"].status, "Imported")

if __name__ == "__main__":
    unittest.main()
