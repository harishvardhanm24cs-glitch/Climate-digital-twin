import unittest
from module1_data_integration.backend.acquisition.dataset_queue import DatasetQueueManager

class TestDatasetQueueManager(unittest.TestCase):
    def setUp(self):
        self.queue_manager = DatasetQueueManager()

    def test_queue_initialization(self):
        q = self.queue_manager.get_queue()
        self.assertGreater(len(q), 0)
        self.assertEqual(q[0]["file_name"], "rainfall_2024.nc")

    def test_add_to_queue(self):
        item = self.queue_manager.add_to_queue("new_stream.tif", "GeoTIFF Feed", "500 MB")
        self.assertEqual(item["status"], "Queued")
        self.assertEqual(len(self.queue_manager.get_queue()), 5)

if __name__ == "__main__":
    unittest.main()
