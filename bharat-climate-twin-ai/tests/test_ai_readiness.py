import os
import sys
import json
import unittest
import tempfile
import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from module3_ai_readiness.backend.quality_assessment import RepositoryQualityAssessment
from module3_ai_readiness.backend.feature_assessment import FeatureCompletenessAssessment
from module3_ai_readiness.backend.spatial_assessment import SpatialReadinessAssessment
from module3_ai_readiness.backend.temporal_assessment import TemporalReadinessAssessment
from module3_ai_readiness.backend.metadata_assessment import MetadataIntegrityAssessment
from module3_ai_readiness.backend.readiness_validator import ReadinessValidator
from module3_ai_readiness.backend.recommendation_engine import RecommendationEngine
from module3_ai_readiness.backend.readiness_engine import ClimateReadinessEngine


# ─── Full snapshot fixture ────────────────────────────────────
FULL_SNAPSHOT = {
    "analysis":  {"regional": {"status": "ok"}, "trend": {"status": "ok"}},
    "features":  {
        "temporal": {"value": 1, "status": "ok"},
        "spatial":  {"value": 1, "status": "ok"},
        "climate":  {"value": 1, "status": "ok"},
        "quality":  {"value": 1, "status": "ok"},
    },
    "indices": {
        "climate": {"status": "ok"},
        "district": {
            # Pre-populated so SpatialReadinessAssessment extracts districts
            "districts": {
                d: {"score": 80.0}
                for d in [
                    "Chennai", "Coimbatore", "Madurai", "Trichy", "Salem",
                    "Vellore", "Thanjavur", "Kanyakumari", "Dindigul", "Erode",
                    "Tirunelveli", "Tiruppur", "Thoothukudi", "Namakkal", "Karur",
                ]
            }
        },
    },
    "anomalies": {"rainfall": {"status": "ok"}},
    "metadata":  {
        "version":    "1.0.0",
        "timestamp":  datetime.datetime.now(datetime.timezone.utc).isoformat() + "Z",
        "region":     "Tamil Nadu, India",
        "lineage":    {"analysis_version": "3.1.0"},
        "quality":    "VALIDATED",
        "confidence": "HIGH",
        "source":     "Bharat Climate Twin Platform",
    },
}


# ─────────────────────────────────────────────────────────────
class TestRepositoryQualityAssessment(unittest.TestCase):
    """Repository completeness dimension."""

    def test_full_snapshot_scores_100(self):
        result = RepositoryQualityAssessment.assess(FULL_SNAPSHOT)
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["status"], "PASS")

    def test_empty_snapshot_scores_0(self):
        result = RepositoryQualityAssessment.assess({})
        self.assertEqual(result["score"], 0.0)

    def test_partial_snapshot_degrades(self):
        partial = {"analysis": {"x": 1}, "features": {"y": 1}}
        result = RepositoryQualityAssessment.assess(partial)
        self.assertLess(result["score"], 100.0)
        self.assertGreater(len(result["missing_profiles"]), 0)


class TestFeatureCompletenessAssessment(unittest.TestCase):
    """Feature completeness dimension."""

    def test_all_features_present_and_non_empty(self):
        result = FeatureCompletenessAssessment.assess(FULL_SNAPSHOT["features"])
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["status"], "PASS")

    def test_empty_feature_detected(self):
        features = {
            "temporal": {"value": 1},
            "spatial":  {"status": "unavailable"},
            "climate":  {"value": 1},
            "quality":  {"value": 1},
        }
        result = FeatureCompletenessAssessment.assess(features)
        self.assertIn("spatial", result["empty_features"])
        self.assertLess(result["score"], 100.0)

    def test_missing_feature_detected(self):
        features = {"temporal": {"value": 1}}
        result = FeatureCompletenessAssessment.assess(features)
        self.assertIn("spatial",  result["missing_features"])
        self.assertIn("climate",  result["missing_features"])
        self.assertIn("quality",  result["missing_features"])


class TestSpatialReadinessAssessment(unittest.TestCase):
    """Spatial coverage dimension."""

    def test_all_districts_covered(self):
        from module3_ai_readiness.backend.readiness_config import TAMIL_NADU_DISTRICTS
        districts = {d: {"temp": 35.0} for d in TAMIL_NADU_DISTRICTS}
        result = SpatialReadinessAssessment.assess(districts)
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["total_covered"], len(TAMIL_NADU_DISTRICTS))

    def test_empty_districts_scores_0(self):
        result = SpatialReadinessAssessment.assess({})
        self.assertEqual(result["score"], 0.0)
        self.assertEqual(result["status"], "DEGRADED")

    def test_partial_coverage_detected(self):
        result = SpatialReadinessAssessment.assess({"Chennai": {}, "Madurai": {}})
        self.assertLess(result["score"], 100.0)
        self.assertGreater(len(result["missing_districts"]), 0)


class TestTemporalReadinessAssessment(unittest.TestCase):
    """Temporal coverage dimension."""

    def test_fresh_snapshot_passes(self):
        ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + "+00:00"
        result = TemporalReadinessAssessment.assess({
            "timestamp": ts,
            "lineage": {"analysis_version": "3.1.0"}
        })
        self.assertTrue(result["freshness_ok"])
        self.assertTrue(result["lineage_present"])
        self.assertGreaterEqual(result["score"], 100.0)

    def test_old_snapshot_fails_freshness(self):
        old_ts = (
            datetime.datetime.now(datetime.timezone.utc)
            - datetime.timedelta(hours=30)
        ).isoformat() + "Z"
        result = TemporalReadinessAssessment.assess({
            "timestamp": old_ts,
            "lineage": {"x": 1}
        })
        self.assertFalse(result["freshness_ok"])
        self.assertLess(result["score"], 100.0)

    def test_missing_timestamp_adds_issue(self):
        result = TemporalReadinessAssessment.assess({})
        self.assertFalse(result["freshness_ok"])
        self.assertTrue(len(result["issues"]) > 0)


class TestMetadataIntegrityAssessment(unittest.TestCase):
    """Metadata integrity dimension."""

    def test_full_metadata_scores_100(self):
        result = MetadataIntegrityAssessment.assess(FULL_SNAPSHOT["metadata"])
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["status"], "PASS")

    def test_empty_metadata_scores_0(self):
        result = MetadataIntegrityAssessment.assess({})
        self.assertEqual(result["score"], 0.0)

    def test_null_metadata_scores_0(self):
        result = MetadataIntegrityAssessment.assess(None)
        self.assertEqual(result["score"], 0.0)

    def test_partial_metadata_detected(self):
        result = MetadataIntegrityAssessment.assess({"version": "1.0.0"})
        self.assertLess(result["score"], 100.0)
        self.assertIn("timestamp", result["missing_keys"])


class TestReadinessValidator(unittest.TestCase):
    """Gate validator."""

    def test_all_above_minimum_passes(self):
        scores = {
            "repository_completeness": 100,
            "feature_completeness":    100,
            "quality_score":           100,
            "temporal_coverage":       100,
            "spatial_coverage":        100,
            "metadata_integrity":      100,
        }
        result = ReadinessValidator.validate(scores)
        self.assertTrue(result["gate_passed"])
        self.assertEqual(result["status"], "PASS")

    def test_low_spatial_fails_gate(self):
        scores = {
            "repository_completeness": 100,
            "feature_completeness":    100,
            "quality_score":           100,
            "temporal_coverage":       100,
            "spatial_coverage":        30,   # below 60%
            "metadata_integrity":      100,
        }
        result = ReadinessValidator.validate(scores)
        self.assertFalse(result["gate_passed"])
        self.assertEqual(result["status"], "FAIL")


class TestRecommendationEngine(unittest.TestCase):
    """Recommendation engine."""

    def test_no_issues_returns_ok(self):
        scores = {k: 100.0 for k in ["repository_completeness","feature_completeness",
                                       "quality_score","temporal_coverage","spatial_coverage","metadata_integrity"]}
        recs = RecommendationEngine.generate(scores, {})
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0]["priority"], "OK")

    def test_missing_profile_generates_critical(self):
        scores = {"repository_completeness": 60.0}
        details = {"repository": {"missing_profiles": ["anomalies"]}}
        recs = RecommendationEngine.generate(scores, details)
        priorities = [r["priority"] for r in recs]
        self.assertIn("CRITICAL", priorities)


class TestReadinessEngineIntegration(unittest.TestCase):
    """Full pipeline integration test."""

    def test_run_assessment_returns_report(self):
        engine = ClimateReadinessEngine(snapshot=FULL_SNAPSHOT)
        report = engine.run_assessment()
        self.assertIn("ai_readiness_score", report)
        self.assertIn("gate", report)
        self.assertIn("recommendations", report)
        self.assertIsInstance(report["ai_readiness_score"], float)

    def test_full_snapshot_scores_high(self):
        engine = ClimateReadinessEngine(snapshot=FULL_SNAPSHOT)
        report = engine.run_assessment()
        self.assertGreaterEqual(report["ai_readiness_score"], 85.0)

    def test_empty_snapshot_scores_low(self):
        engine = ClimateReadinessEngine(snapshot={})
        report = engine.run_assessment()
        self.assertLess(report["ai_readiness_score"], 50.0)

    def test_gate_passes_with_full_snapshot(self):
        engine = ClimateReadinessEngine(snapshot=FULL_SNAPSHOT)
        report = engine.run_assessment()
        self.assertEqual(report["gate"]["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
