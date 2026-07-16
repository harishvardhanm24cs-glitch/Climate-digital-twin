import os
import sys
import json
import unittest
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from module3_intelligence_repository.backend.repository_cache import RepositoryCache
from module3_intelligence_repository.backend.repository_validator import RepositoryValidator
from module3_intelligence_repository.backend.repository_service import ClimateRepositoryService
from module3_intelligence_repository.backend.repository_manager import ClimateRepositoryManager


class TestRepositoryCache(unittest.TestCase):
    """Tests for the in-memory cache layer."""

    def setUp(self):
        self.cache = RepositoryCache()

    def test_set_and_get(self):
        self.cache.set("test_key", {"value": 42}, ttl_seconds=60)
        result = self.cache.get("test_key")
        self.assertIsNotNone(result)
        self.assertEqual(result["value"], 42)

    def test_miss_returns_none(self):
        result = self.cache.get("nonexistent_key")
        self.assertIsNone(result)

    def test_invalidate(self):
        self.cache.set("remove_me", "data", ttl_seconds=60)
        self.cache.invalidate("remove_me")
        self.assertIsNone(self.cache.get("remove_me"))

    def test_clear(self):
        self.cache.set("a", 1, ttl_seconds=60)
        self.cache.set("b", 2, ttl_seconds=60)
        self.cache.clear()
        status = self.cache.get_status()
        self.assertEqual(status["cache_size"], 0)

    def test_cache_status_healthy(self):
        self.cache.set("current_analysis", {"data": "x"}, ttl_seconds=300)
        status = self.cache.get_status()
        self.assertEqual(status["status"], "HEALTHY")
        self.assertIn("current_analysis", status["cached_keys"])


class TestRepositoryValidator(unittest.TestCase):
    """Tests for the snapshot schema validator."""

    def test_valid_snapshot_passes(self):
        snapshot = {
            "analysis": {"regional": {}},
            "features": {"temporal": {}},
            "indices": {"climate": {}},
            "anomalies": {"rainfall": {}},
            "metadata": {
                "version": "1.0.0",
                "timestamp": "2026-06-28T03:09:00Z",
                "lineage": {}
            }
        }
        result = RepositoryValidator.validate_snapshot(snapshot)
        self.assertEqual(result["validation_status"], "PASS")

    def test_missing_profile_fails(self):
        snapshot = {"analysis": {}, "features": {}}  # missing indices, anomalies, metadata
        result = RepositoryValidator.validate_snapshot(snapshot)
        self.assertEqual(result["validation_status"], "FAIL")
        self.assertTrue(any("indices" in e for e in result["errors"]))

    def test_missing_metadata_key_fails(self):
        snapshot = {
            "analysis": {}, "features": {}, "indices": {}, "anomalies": {},
            "metadata": {"version": "1.0.0"}  # missing timestamp and lineage
        }
        result = RepositoryValidator.validate_snapshot(snapshot)
        self.assertEqual(result["validation_status"], "FAIL")


class TestRepositoryService(unittest.TestCase):
    """Tests for the public API service layer."""

    def setUp(self):
        self.snapshot = {
            "analysis": {"regional": {"status": "ok"}},
            "features": {"temporal": {"status": "ok"}},
            "indices": {"climate": {"status": "ok"}},
            "anomalies": {"rainfall": {"status": "ok"}},
            "metadata": {
                "version": "1.0.0",
                "timestamp": "2026-06-28T03:09:00Z",
                "lineage": {"analysis_version": "3.1.0"}
            }
        }
        self.service = ClimateRepositoryService(snapshot=self.snapshot)

    def test_get_current_analysis(self):
        data = self.service.getCurrentAnalysis()
        self.assertIn("regional", data)

    def test_get_current_features(self):
        data = self.service.getCurrentFeatures()
        self.assertIn("temporal", data)

    def test_get_current_indices(self):
        data = self.service.getCurrentIndices()
        self.assertIn("climate", data)

    def test_get_current_anomalies(self):
        data = self.service.getCurrentAnomalies()
        self.assertIn("rainfall", data)

    def test_get_metadata(self):
        meta = self.service.getMetadata()
        self.assertEqual(meta["version"], "1.0.0")
        self.assertIn("lineage", meta)

    def test_cache_is_populated_after_first_call(self):
        self.service.getCurrentAnalysis()
        status = self.service.getCacheStatus()
        self.assertIn("current_analysis", status["cached_keys"])


class TestRepositoryManager(unittest.TestCase):
    """Integration tests for the repository manager build pipeline."""

    def test_build_returns_service(self):
        manager = ClimateRepositoryManager()
        service = manager.build()
        self.assertIsNotNone(service)
        self.assertIsInstance(service, ClimateRepositoryService)

    def test_snapshot_has_metadata_version(self):
        manager = ClimateRepositoryManager()
        manager.build()
        self.assertIn("version", manager.snapshot.get("metadata", {}))
        self.assertEqual(manager.snapshot["metadata"]["version"], "1.0.0")

    def test_output_files_generated(self):
        manager = ClimateRepositoryManager()
        manager.build()
        for filename in [
            "current_analysis.json",
            "current_features.json",
            "current_indices.json",
            "current_anomalies.json",
            "repository_metadata.json",
            "repository_health.json",
        ]:
            path = os.path.join("reports", filename)
            self.assertTrue(os.path.exists(path), f"Missing: {filename}")


if __name__ == "__main__":
    unittest.main()
