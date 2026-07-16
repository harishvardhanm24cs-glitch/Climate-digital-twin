import os
import sys
import datetime

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from ai_engine.intelligence.anomaly_engine import ClimateAnomalyEngine
from ai_engine.intelligence.decision_support import DecisionSupportEngine
from backend.services.prediction_service import DigitalTwinPredictionService
from backend.routes.prediction_routes import get_grid_forecast, run_scenario_prediction
from backend.schemas.prediction_schemas import PredictionRequest

def print_header(title):
    print("\n" + "=" * 65)
    print(f" {title}")
    print("=" * 65)

def test_step(description, condition_func):
    try:
        success, details = condition_func()
        if success:
            print(f"  [PASS] {description}")
            if details:
                print(f"    -> {details}")
            return True
        else:
            print(f"  [FAIL] {description}")
            if details:
                print(f"    -> ERROR: {details}")
            return False
    except Exception as e:
        print(f"  [FAIL] {description}")
        print(f"    -> CRASHED: {str(e)}")
        return False

def verify_all():
    print_header("Bharat Climate Twin AI - Phase 2C.9 & 2C.10 Intelligence Verification")
    results = []
    anomaly_engine = ClimateAnomalyEngine()
    decision_engine = DecisionSupportEngine()

    # 1. Test Baseline Deviation Anomaly Detection (Phase 2C.9)
    def test_anomaly_detection():
        dummy_feats = {"temperature_30day_avg": 30.0, "rainfall_30day_avg": 1.0, "drought_index": 2.0}
        anomalies = anomaly_engine.detect_anomalies(dummy_feats, predicted_rain=110.0, predicted_max_temp=41.5, predicted_min_temp=18.0)
        types = [a["anomaly_type"] for a in anomalies]
        valid = ("Heatwave" in types and "Extreme Rainfall" in types and "Long Dry Spell" in types)
        if valid:
            return True, f"Detected baseline deviation anomalies: {types}"
        return False, f"Anomaly detection check failed. Returned: {types}"
    results.append(test_step("Phase 2C.9: Climate Anomaly Baseline Deviation Engine", test_anomaly_detection))

    # 2. Test Labeled Decision Support Advisories (Phase 2C.10)
    def test_decision_support():
        dummy_feats = {"risk_score": 3.0}
        anomalies = [{"anomaly_type": "Extreme Rainfall"}]
        recs = decision_engine.generate_recommendations(dummy_feats, predicted_rain=85.0, predicted_max_temp=35.0, predicted_min_temp=20.0, anomalies=anomalies)
        
        cats = [r["category"] for r in recs]
        sources = [r["source_type"] for r in recs]
        
        has_all_cats = all(c in cats for c in ["Potential Flood Risk", "Suggested Reservoir Monitoring", "Agriculture Advisory"])
        has_valid_sources = all(s in ["rule-based", "model-based"] for s in sources)
        
        if has_all_cats and has_valid_sources:
            return True, f"Generated {len(recs)} advisories across categories {cats}. Source Labels: {sources}"
        return False, f"Decision support check failed. Categories={cats}, Sources={sources}"
    results.append(test_step("Phase 2C.10: Decision Support Engine (Rule & Model Labeled Advisories)", test_decision_support))

    # 3. Test Prediction Service Operational Intelligence Enrichment
    class MockRepo:
        def get_state(self, g_id, dt): return None
    mock_service = DigitalTwinPredictionService(None, MockRepo())

    def test_service_operational_payload():
        res = mock_service.predict_for_grid("IN_GRID_1300_8025", datetime.date(2026, 6, 27))
        h1 = res.horizons[0]
        valid = (
            hasattr(h1, "anomalies") and
            hasattr(h1, "recommendations") and
            len(h1.recommendations) >= 3 and
            h1.recommendations[0].source_type in ["rule-based", "model-based"]
        )
        if valid:
            rec_sample = h1.recommendations[0]
            return True, f"Prediction Response Enriched! Recommendations count={len(h1.recommendations)}. Sample: [{rec_sample.category}] '{rec_sample.title}' (Label: {rec_sample.source_type})"
        return False, f"Operational payload enrichment missing expected attributes: {h1}"
    results.append(test_step("Prediction Service Operational Intelligence Payload Integration", test_service_operational_payload))

    # 4. Test FastAPI Route Handler Response Validation
    def test_route_handler_intelligence():
        req = PredictionRequest(
            grid_id="IN_GRID_1300_8025",
            date=datetime.date(2026, 6, 27),
            features={"max_temperature": 42.0, "rainfall_trend": 10.0}
        )
        res = run_scenario_prediction(req, service=mock_service)
        h1 = res.horizons[0]
        valid = (len(h1.recommendations) == 3 and h1.recommendations[0].source_type is not None)
        if valid:
            return True, f"HTTP Route handler returns verified operational payload! Top Recommendation: '{h1.recommendations[0].title}' labeled as '{h1.recommendations[0].source_type}'"
        return False, f"Route handler check failed: {res}"
    results.append(test_step("FastAPI Route Handler Operational Decision Payload Validation", test_route_handler_intelligence))

    # Summary Report
    print_header("Acceptance Test Status Report")
    total = len(results)
    passed = sum(1 for r in results if r)
    print(f"  TOTAL CHECKS: {total}")
    print(f"  PASSED      : {passed}")
    print(f"  FAILED      : {total - passed}")
    print("-" * 65)

    if passed == total:
        print("  [SUCCESS] PHASE 2C.9 & PHASE 2C.10 INTELLIGENCE ENGINES ARE FULLY VERIFIED!")
        sys.exit(0)
    else:
        print("  [FAILURE] SOME ACCEPTANCE CHECKS FAILED. PLEASE AUDIT RECTIFICATIONS")
        sys.exit(1)

if __name__ == "__main__":
    verify_all()
