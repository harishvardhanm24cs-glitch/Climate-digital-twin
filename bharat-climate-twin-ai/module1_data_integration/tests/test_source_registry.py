import unittest
from module1_data_integration.backend.config import DataSourceConfig
from module1_data_integration.backend.source_metadata import SourceMetadata
from module1_data_integration.backend.source_registry import NationalSourceRegistry
from module1_data_integration.backend.source_manager import NationalClimateDataSourceManager

class TestNationalSourceRegistry(unittest.TestCase):
    def setUp(self):
        self.config = DataSourceConfig()
        self.manager = NationalClimateDataSourceManager(self.config)

    def test_registered_sources_count(self):
        sources = self.manager.registry.get_all_sources()
        self.assertEqual(len(sources), 5)
        self.assertIn("IMD", sources)
        self.assertIn("INSAT", sources)
        self.assertIn("MOSDAC", sources)
        self.assertIn("Bhuvan", sources)
        self.assertIn("NICES", sources)

    def test_imd_metadata_integrity(self):
        imd = self.manager.registry.get_source("IMD")
        self.assertIsNotNone(imd)
        self.assertEqual(imd.status, "CONNECTED")
        self.assertGreater(imd.file_count, 1000)

if __name__ == "__main__":
    unittest.main()
