import unittest
from module1_data_integration.backend.repository.repository_service import NationalClimateRepositoryService

class TestRepositoryService(unittest.TestCase):
    def setUp(self):
        self.service = NationalClimateRepositoryService()

    def test_get_observation(self):
        obs = self.service.get_observation("OBS_IN_GRID_1300_8025_20240101")
        self.assertIsNotNone(obs)
        self.assertEqual(obs["rainfall_mm"], 14.5)

    def test_get_region(self):
        res = self.service.get_region(13.0, 14.0, 80.0, 81.0)
        self.assertGreater(len(res), 0)

    def test_get_date(self):
        res = self.service.get_date("2024-01-01")
        self.assertEqual(len(res), 2)

if __name__ == "__main__":
    unittest.main()
